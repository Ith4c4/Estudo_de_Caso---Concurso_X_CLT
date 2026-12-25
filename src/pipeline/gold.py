"""Gold: contagens, percentual sem salário e medianas exatas por recorte."""
from pyspark import pipelines as dp

import regras


@dp.materialized_view(
    name="rais_concurso.gold.indicadores",
    comment=regras.comentario_gold(spark.conf.get("rais.origem")),
)
def indicadores():
    return spark.sql(regras.GOLD.format(origem="rais_concurso.silver.vinculos"))
