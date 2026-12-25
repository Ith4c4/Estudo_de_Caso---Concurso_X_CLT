"""Monta no DuckDB as mesmas visões que o pipeline monta no Databricks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline"))
import regras  # noqa: E402


def criar_visoes(con, parquet: str | list[str]) -> None:
    """classificada: todas as linhas, com grupo. silver: só os vínculos analisados, tratados."""
    con.execute(f"""
        CREATE OR REPLACE VIEW classificada AS
        SELECT *, {regras.GRUPO} AS grupo
        FROM read_parquet({[parquet] if isinstance(parquet, str) else parquet}, hive_partitioning = false)
    """)
    con.execute(f"""
        CREATE OR REPLACE VIEW silver AS
        SELECT {", ".join(regras.SILVER_COLUNAS)}
        FROM classificada
        WHERE ({regras.ATIVO}) AND ({regras.NAO_ABANDONADO})
    """)
