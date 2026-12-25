"""Gold em estrela: os fatos da fase B e as dimensões."""
from pyspark import pipelines as dp

import perguntas
import regras

GOLD = "rais_concurso.gold"


def tabela(nome: str, comentario: str, sql: str) -> None:
    dp.materialized_view(name=f"{GOLD}.{nome}", comment=comentario)(lambda: spark.sql(sql))


@dp.materialized_view(name=f"{GOLD}.dim_municipio", comment="Municípios com UF, região, população e faixa (IBGE 2025)")
def dim_municipio():
    return spark.read.parquet(spark.conf.get("rais.dimensoes") + "/dim_municipio.parquet")


tabela("fato_vinculos", "Um vínculo ativo em 31/12 e não abandonado por linha",
       perguntas.FATO_VINCULOS.format(silver="rais_concurso.silver.vinculos", dim=f"{GOLD}.dim_municipio"))
# sobre a bronze: a silver já tirou quem não está ativo em 31/12
tabela("fato_desligamentos", "Quem começou o ano empregado, contado por combinação de dimensões e motivo de saída",
       perguntas.FATO_DESLIGAMENTOS.format(
           classificada=f"(SELECT *, {regras.GRUPO} AS grupo FROM rais_concurso.bronze.vinculos)"))
for nome, sql, comentario in [
    ("dim_ocupacao", perguntas.DIM_OCUPACAO, "Códigos CBO e a profissão estudada"),
    ("dim_escolaridade", perguntas.DIM_ESCOLARIDADE, "Níveis de escolaridade"),
    ("dim_grupo", perguntas.DIM_GRUPO, "Grupos de vínculo e esfera"),
]:
    tabela(nome, comentario, sql.format(fato=f"{GOLD}.fato_vinculos"))
