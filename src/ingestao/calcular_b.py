"""Calcula no PC as tabelas da fase B sobre o Brasil e guarda em dados/brasil.duckdb."""
import sys
import time

import duckdb

import silver_local
import perguntas
import regras
from filtrar import RAIZ

BANCO = RAIZ / "dados/brasil.duckdb"
PARQUET = (RAIZ / "dados/parquet/brasil/ano=2025/*.parquet").as_posix()
DIM = (RAIZ / "dados/parquet/dimensoes/dim_municipio.parquet").as_posix()


def criar_dimensao(con) -> None:
    con.execute(f"CREATE OR REPLACE TEMP VIEW dim_municipio AS SELECT * FROM read_parquet('{DIM}')")


def calcular(con, parquet) -> None:
    """Monta no banco as tabelas da fase B sobre os arquivos dados."""
    silver_local.criar_visoes(con, parquet)
    criar_dimensao(con)
    for nome, sql in [
        ("fato_vinculos", perguntas.FATO_VINCULOS.format(silver="silver", dim="dim_municipio")),
        ("fato_desligamentos", perguntas.FATO_DESLIGAMENTOS.format(classificada="classificada")),
        ("picos", perguntas.PICOS.format(deslig="fato_desligamentos")),
        ("b0_brasil", perguntas.B0_BRASIL.format(fato="fato_vinculos")),
        ("b1_estados", perguntas.B1_ESTADOS.format(fato="fato_vinculos")),
        ("b2_profissoes", perguntas.B2_PROFISSOES.format(fato="fato_vinculos")),
        ("b3_desligamentos", perguntas.B3_DESLIGAMENTOS.format(deslig="fato_desligamentos")),
        ("b4_cidades", perguntas.B4_CIDADES.format(fato="fato_vinculos")),
    ]:
        inicio = time.time()
        con.execute(f"CREATE OR REPLACE TABLE {nome} AS {sql}")
        linhas = con.execute(f"SELECT count(*) FROM {nome}").fetchone()[0]
        print(f"{nome}: {linhas} linhas em {time.time() - inicio:.0f} s", flush=True)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect(str(BANCO))
    con.execute("SET enable_progress_bar = false")
    calcular(con, PARQUET)

    # Parada 3: código fora da tabela, ou soma que não fecha
    comecaram, desconhecidos = con.execute(f"""SELECT count(*), count(*) FILTER (WHERE ({regras.MOTIVO_GRUPO}) = 'desconhecido')
        FROM classificada WHERE {regras.COMECOU_ANO}""").fetchone()
    na_fato = con.execute("SELECT sum(vinculos) FROM fato_desligamentos").fetchone()[0]
    abertas = con.execute("""SELECT count(*) FROM (SELECT 1 FROM b3_desligamentos
        GROUP BY tempo_casa, grupo, esfera, escolaridade, contrato, variante
        HAVING sum(saidas) <> max(comecaram))""").fetchone()[0]
    estados = con.execute("""SELECT escolaridade, tempo_casa, count(*) FROM b1_estados GROUP BY ALL""").fetchall()
    analisados = con.execute("SELECT count(*) FROM fato_vinculos").fetchone()[0]
    print(f"começaram o ano {comecaram} | nos desligamentos {na_fato} | desconhecidos {desconhecidos} "
          f"| recortes que não fecham {abertas}")
    print(f"analisados {analisados} | estados por recorte da B1 {estados}")
    if desconhecidos or abertas or comecaram != na_fato or any(n != 26 for _, _, n in estados):
        raise SystemExit("PARADA 3")


if __name__ == "__main__":
    main()
