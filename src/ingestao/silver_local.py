"""Monta no DuckDB as mesmas visões que o pipeline monta no Databricks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import regras  # noqa: E402


def criar_visoes(con, parquet: str) -> None:
    """classificada: todas as linhas, com grupo. silver: só os vínculos analisados, tratados."""
    con.execute(f"""
        CREATE OR REPLACE VIEW classificada AS
        SELECT *, {regras.GRUPO} AS grupo
        FROM read_parquet('{parquet}', hive_partitioning = false)
    """)
    con.execute(f"""
        CREATE OR REPLACE VIEW silver AS
        SELECT ano, municipio, tipo_vinculo, natureza, cbo, categoria, idade, grupo,
               {regras.ESFERA} AS esfera,
               {regras.ESCOLARIDADE} AS escolaridade,
               {regras.SALARIO} AS salario,
               {regras.SALARIO_HORA} AS salario_hora,
               try_cast(horas AS DOUBLE) AS horas,
               {regras.TEMPO_MESES} AS tempo_meses
        FROM classificada
        WHERE ({regras.ATIVO}) AND ({regras.NAO_ABANDONADO})
    """)
