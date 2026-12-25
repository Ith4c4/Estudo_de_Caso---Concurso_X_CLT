"""Bronze: o Parquet como chegou do PC, sem filtro nem tradução."""
from pyspark import pipelines as dp


@dp.materialized_view(
    name="rais_concurso.bronze.vinculos",
    comment="Vínculos da RAIS como vieram do arquivo, sem filtro",
)
def vinculos():
    return spark.read.parquet(spark.conf.get("rais.origem"))
