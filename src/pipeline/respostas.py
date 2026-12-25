"""As tabelas de resultado da fase B, com o mesmo SQL que roda no PC."""
from pyspark import pipelines as dp

import perguntas

GOLD = "rais_concurso.gold"
FATO = f"{GOLD}.fato_vinculos"


def tabela(nome: str, comentario: str, sql: str) -> None:
    dp.materialized_view(name=f"{GOLD}.{nome}", comment=comentario)(lambda: spark.sql(sql))


tabela("b0_brasil", "Brasil por esfera, até 36 meses", perguntas.B0_BRASIL.format(fato=FATO))
tabela("b1_estados", "Municipal contra o privado, estado por estado", perguntas.B1_ESTADOS.format(fato=FATO))
tabela("b2_profissoes", "Profissões, até 36 meses", perguntas.B2_PROFISSOES.format(fato=FATO))
tabela("b3_desligamentos", "Quem é mandado embora",
       perguntas.B3_DESLIGAMENTOS.format(deslig=f"{GOLD}.fato_desligamentos"))
tabela("b4_cidades", "Municipal contra o privado por tamanho de cidade", perguntas.B4_CIDADES.format(fato=FATO))
