"""Compara o Databricks com o PC, sobre a mesma amostra. Sai com erro se algo divergir.

Precisa do Databricks CLI no PATH (ou em DATABRICKS_CLI) e do perfil free.
"""
import json
import math
import os
import shutil
import subprocess
import sys

import duckdb

import silver_local
import regras
from filtrar import RAIZ

CLI = os.environ.get("DATABRICKS_CLI") or shutil.which("databricks")
TABELA = "rais_concurso.silver.vinculos"
MEDIDAS = ["salario", "salario_hora", "tempo_meses"]
POR_GRUPO = ("SELECT grupo, esfera, count(*), "
             + ", ".join(f"sum({c})" for c in MEDIDAS) + ", "
             + ", ".join(f"count(*) - count({c})" for c in MEDIDAS)
             + " FROM {tabela} GROUP BY grupo, esfera ORDER BY grupo, esfera")
NOMES = ["vinculos"] + [f"soma_{c}" for c in MEDIDAS] + [f"vazios_{c}" for c in MEDIDAS]
# contagens das regras de qualidade na última execução do pipeline
EXPECTATIONS = f"""
WITH ultima AS (
  SELECT origin.update_id AS id FROM event_log(TABLE({TABELA}))
  WHERE event_type = 'create_update' ORDER BY timestamp DESC LIMIT 1)
SELECT e.name AS regra, sum(e.failed_records) AS reprovados
FROM (
  SELECT explode(from_json(details:flow_progress.data_quality.expectations,
         'array<struct<name:string,dataset:string,passed_records:bigint,failed_records:bigint>>')) AS e
  FROM event_log(TABLE({TABELA})), ultima
  WHERE event_type = 'flow_progress' AND origin.update_id = ultima.id)
GROUP BY e.name"""


def no_databricks(sql: str) -> list[list]:
    saida = subprocess.run([CLI, "experimental", "aitools", "tools", "query", sql, "--profile", "free"],
                           capture_output=True, encoding="utf-8", check=True).stdout
    return [list(linha.values()) for linha in json.loads(saida[saida.index("["):])]


def igual(pc, nuvem) -> bool:
    if pc is None or nuvem is None:
        return pc is None and nuvem is None
    return math.isclose(float(pc), float(nuvem), rel_tol=1e-9)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/amostra/ano=2025/vinculos.parquet").as_posix())
    divergencias = []

    # a consulta do CLI devolve as colunas em ordem alfabética: os apelidos preservam a ordem
    colunas = ["a_grupo", "b_esfera"] + [f"c{i}_{n}" for i, n in enumerate(NOMES)]
    nuvem_sql = f"SELECT * FROM ({POR_GRUPO.format(tabela=TABELA)}) AS t({', '.join(colunas)}) ORDER BY 1, 2"
    pc = {(l[0], l[1]): l[2:] for l in con.execute(POR_GRUPO.format(tabela="silver")).fetchall()}
    nuvem = {(l[0], l[1]): l[2:] for l in no_databricks(nuvem_sql)}

    print(f"grupo | esfera | {' | '.join(NOMES)}  (valores do PC; DIVERGE marca diferença)")
    for chave in sorted(pc.keys() | nuvem.keys()):
        a, b = pc.get(chave), nuvem.get(chave)
        ruins = [n for n, x, y in zip(NOMES, a or [], b or []) if not igual(x, y)] if a and b else ["linha ausente"]
        if ruins:
            divergencias.append(f"{chave}: {ruins} PC={a} Databricks={b}")
        valores = [("-" if v is None else f"{v:.2f}" if isinstance(v, float) else str(v)) for v in (a or [])]
        print(" | ".join([*chave, *valores]) + ("  DIVERGE" if ruins else ""))

    con.execute(f"""CREATE VIEW todas AS SELECT {", ".join(regras.SILVER_COLUNAS)} FROM classificada""")
    reprovados = dict(no_databricks(EXPECTATIONS))
    mantidas = f"({regras.ATIVO}) AND ({regras.NAO_ABANDONADO})"
    print("\nregra | PC, todas as linhas | PC, só as mantidas | Databricks")
    for nome, regra in (regras.REGRAS_DESCARTE | regras.REGRAS_AVISO).items():
        todas, depois = con.execute(f"""SELECT count(*) FILTER (WHERE NOT ({regra})),
            count(*) FILTER (WHERE NOT ({regra}) AND {mantidas}) FROM todas""").fetchone()
        valor = reprovados.get(nome)
        print(f"{nome} | {todas} | {depois} | {valor}")
        if valor is None or int(valor) != todas:
            divergencias.append(f"regra {nome}: PC={todas} Databricks={valor}")

    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(divergencias) if divergencias else "Nenhuma divergência."))
    sys.exit(1 if divergencias else 0)


if __name__ == "__main__":
    main()
