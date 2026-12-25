"""Silver: só os vínculos analisados, com tipos convertidos e as colunas de classificação."""
from pyspark import pipelines as dp

import regras


@dp.materialized_view(
    name="rais_concurso.silver.vinculos",
    comment="Vínculos ativos em 31/12 e não abandonados, classificados",
)
@dp.expect_all_or_drop(regras.REGRAS_DESCARTE)
@dp.expect_all(regras.REGRAS_AVISO)
def vinculos():
    return (spark.read.table("rais_concurso.bronze.vinculos")
            .selectExpr("*", f"{regras.GRUPO} AS grupo")
            .selectExpr(*regras.SILVER_COLUNAS))
