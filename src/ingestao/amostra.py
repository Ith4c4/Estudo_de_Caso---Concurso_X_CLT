"""Sorteia a amostra pequena que vai primeiro para o Databricks.

As linhas saem como vieram (a bronze recebe o dado bruto): o grupo só é usado para escolher.
"""
import sys
from pathlib import Path

import duckdb

import silver_local
import regras
from filtrar import RAIZ

LIMITES = {"analisado": 200, "inativo": 20, "abandonado": 20}  # por grupo e esfera


def amostrar(con, destino: Path, limites: dict[str, int] = LIMITES) -> list[tuple]:
    """Grava a amostra tirada de `classificada` e devolve (grupo, esfera, motivo, linhas)."""
    teto = " ".join(f"WHEN '{motivo}' THEN {n}" for motivo, n in limites.items())
    # hash da linha inteira: a mesma escolha a cada execução
    con.execute(f"""CREATE OR REPLACE TEMP TABLE sorteio AS
        WITH marcada AS (
            SELECT *, {regras.ESFERA} AS esfera,
                   CASE WHEN NOT ({regras.ATIVO}) THEN 'inativo'
                        WHEN NOT ({regras.NAO_ABANDONADO}) THEN 'abandonado'
                        ELSE 'analisado' END AS motivo
            FROM classificada c)
        SELECT * FROM marcada m
        QUALIFY row_number() OVER (PARTITION BY grupo, esfera, motivo ORDER BY hash(m)) <= CASE motivo {teto} END""")
    destino.parent.mkdir(parents=True, exist_ok=True)
    con.execute(f"""COPY (SELECT * EXCLUDE (grupo, esfera, motivo) FROM sorteio ORDER BY ALL)
        TO '{destino.as_posix()}' (FORMAT parquet)""")
    return con.execute("SELECT grupo, esfera, motivo, count(*) FROM sorteio GROUP BY ALL ORDER BY ALL").fetchall()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/completo/ano=2025/vinculos.parquet").as_posix())
    destino = RAIZ / "dados/parquet/amostra/ano=2025/vinculos.parquet"
    resumo = amostrar(con, destino)
    print("grupo | esfera | motivo | linhas")
    for linha in resumo:
        print(" | ".join(map(str, linha)))
    print(f"\ntotal {sum(l[3] for l in resumo)} linhas, {destino.stat().st_size} bytes em {destino}")


if __name__ == "__main__":
    main()
