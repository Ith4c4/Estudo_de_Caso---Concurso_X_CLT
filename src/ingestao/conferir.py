"""Compara o Databricks com o PC, sobre o mesmo arquivo (argumento: amostra, completo, ou brasil e as UFs). Sai com erro se algo divergir.

Precisa do Databricks CLI no PATH (ou em DATABRICKS_CLI) e do perfil free.
"""
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import duckdb

import silver_local
import regras
from filtrar import RAIZ

CLI = os.environ.get("DATABRICKS_CLI") or shutil.which("databricks")
TABELA = "rais_concurso.silver.vinculos"
GOLD = "rais_concurso.gold.indicadores"
CHAVES_GOLD = ["ano", "tempo_casa", "grupo", "escolaridade", "esfera"]
MEDIDAS_GOLD = ["vinculos", "com_salario", "pct_sem_salario", "salario", "salario_hora", "tempo_meses", "aviso_salario_hora"]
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
    rodada = subprocess.run([CLI, "experimental", "aitools", "tools", "query", sql, "--profile", "free"],
                            capture_output=True, encoding="utf-8")
    if rodada.returncode:
        sys.exit(f"Consulta recusada pelo Databricks:\n{rodada.stderr or rodada.stdout}\n{sql}")
    saida = rodada.stdout
    return [list(linha.values()) for linha in json.loads(saida[saida.index("["):])]


def arquivos_brasil(ufs: list[str], pasta: Path = RAIZ / "dados/parquet/brasil/ano=2025") -> list[str]:
    """Os Parquet das UFs carregadas no degrau (uma UF pode estar em mais de um). Sem UF, todos."""
    arquivos = []
    for uf in ufs or ["*"]:
        achados = sorted(pasta.glob(f"vinculos_{uf}_*.parquet"))
        if not achados:
            raise SystemExit(f"nenhum arquivo da UF {uf} em {pasta}")
        arquivos += [a.as_posix() for a in achados]
    return arquivos


def igual(pc, nuvem) -> bool:
    nuvem = None if nuvem == "" else nuvem  # é como o CLI escreve um nulo
    if pc is None or nuvem is None:
        return pc is None and nuvem is None
    if isinstance(pc, bool):
        return str(pc).lower() == str(nuvem).lower()  # o CLI escreve booleano como texto
    if isinstance(pc, str):
        return pc == nuvem
    return math.isclose(float(pc), float(nuvem), rel_tol=1e-9, abs_tol=1e-9)


def conferir_gold(con) -> list[str]:
    """Recorte por recorte, mais as garantias de chave única e de 'todas' só no nível somado."""
    # c00, c01...: o CLI devolve as colunas em ordem alfabética
    apelidos = [f"c{i:02d}" for i in range(len(CHAVES_GOLD + MEDIDAS_GOLD))]
    colunas = ", ".join(CHAVES_GOLD + MEDIDAS_GOLD)
    n = len(CHAVES_GOLD)
    nuvem = {tuple(l[:n]): l[n:] for l in no_databricks(
        f"SELECT * FROM (SELECT {colunas} FROM {GOLD}) AS t({', '.join(apelidos)})")}
    linhas = con.execute(f"SELECT {colunas} FROM ({regras.GOLD.format(origem='silver')})").fetchall()
    pc = {tuple(map(str, l[:n])): l[n:] for l in linhas}
    divergencias = []
    for chave in sorted(pc.keys() | nuvem.keys()):
        a, b = pc.get(chave), nuvem.get(chave)
        ruins = [n for n, x, y in zip(MEDIDAS_GOLD, a, b) if not igual(x, y)] if a and b else ["recorte ausente"]
        if ruins:
            divergencias.append(f"gold {chave}: {ruins} PC={a} Databricks={b}")

    somado = f"SELECT sum(vinculos) FROM {GOLD} WHERE escolaridade = 'todas' AND esfera = 'todas'"
    duplicados, vazios, total, novatos = no_databricks(f"""SELECT
        (SELECT count(*) FROM (SELECT 1 FROM {GOLD} GROUP BY {", ".join(CHAVES_GOLD)} HAVING count(*) > 1)) AS a,
        (SELECT count(*) FROM {TABELA} WHERE grupo IS NULL OR escolaridade IS NULL OR esfera IS NULL
             OR escolaridade = 'todas' OR esfera = 'todas') AS b,
        ({somado} AND tempo_casa = 'todos') AS c,
        ({somado} AND tempo_casa = 'ate_36_meses') AS d""")[0]
    # a gold é só do Rio; a silver pode ter outros estados
    na_silver, ate_36 = con.execute(
        "SELECT count(*), count(*) FILTER (WHERE tempo_meses <= 36) FROM silver WHERE municipio LIKE '33%'").fetchone()
    print(f"\ngold: {len(nuvem)} recortes (PC: {len(pc)}, linhas na consulta do PC: {len(linhas)})")
    print(f"recortes duplicados {duplicados} | vazios ou 'todas' na silver {vazios} | "
          f"soma dos totais por grupo {total} (silver do PC: {na_silver}) | "
          f"até 36 meses {novatos} (PC: {ate_36})")
    if int(duplicados) or int(vazios) or int(total) != na_silver or int(novatos) != ate_36 or len(pc) != len(linhas):
        divergencias.append("gold: garantia de chave, de 'todas' ou de total falhou")
    return divergencias


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    pasta = sys.argv[1] if len(sys.argv) > 1 else "completo"
    # brasil 33 11 ...: só os arquivos das UFs carregadas
    silver_local.criar_visoes(con, arquivos_brasil(sys.argv[2:]) if pasta == "brasil"
                              else (RAIZ / f"dados/parquet/{pasta}/ano=2025/vinculos.parquet").as_posix())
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

    divergencias += conferir_gold(con)
    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(divergencias) if divergencias else "Nenhuma divergência."))
    sys.exit(1 if divergencias else 0)


if __name__ == "__main__":
    main()
