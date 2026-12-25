"""Regras de classificação em SQL: as mesmas rodam no DuckDB (PC) e no Spark (pipeline).

Todas leem as colunas com os nomes internos, ainda como texto.
"""

_CELETISTAS = "('10', '15', '20', '25', '60', '65', '70', '75')"
_PUBLICO = "natureza LIKE '1%'"
_ESTATAIS = "('2011', '2038')"
# eSocial: militar dos Estados/DF e das Forças Armadas
_CATEGORIAS_MILITARES = "('307', '314')"
# Grupo 0 da CBO vem sem o zero inicial; -1, vazio e zeros são "ignorado"
CBO_MILITAR = "try_cast(trim(cbo) AS INT) BETWEEN 1 AND 99999"

# Vale a primeira regra que bater
GRUPO = f"""CASE
    WHEN {_PUBLICO} AND {CBO_MILITAR} AND categoria IN {_CATEGORIAS_MILITARES} THEN 'militar'
    WHEN {_PUBLICO} AND ({CBO_MILITAR} OR categoria IN {_CATEGORIAS_MILITARES}) THEN 'militar_nao_confirmado'
    WHEN {_PUBLICO} AND tipo_vinculo IN ('30', '31') AND categoria = '410' THEN 'servidor_cedido'
    WHEN {_PUBLICO} AND tipo_vinculo IN ('30', '31') THEN 'servidor'
    WHEN {_PUBLICO} AND tipo_vinculo = '35' THEN 'comissionado'
    WHEN {_PUBLICO} AND tipo_vinculo IN ('95', '96', '97') THEN 'temporario_publico'
    WHEN tipo_vinculo IN {_CELETISTAS} AND ({_PUBLICO} OR natureza IN {_ESTATAIS}) THEN 'celetista_publico'
    WHEN tipo_vinculo IN {_CELETISTAS} AND substr(natureza, 1, 1) IN ('2', '3', '4', '5') THEN 'celetista_privado'
    ELSE 'outros'
END"""

# Usa a coluna grupo, calculada antes
ESFERA = """CASE
    WHEN grupo = 'celetista_privado' THEN 'nao_se_aplica'
    WHEN grupo = 'outros' THEN 'nao_classificado'
    WHEN natureza IN ('1015', '1040', '1074', '1104', '1139', '1163', '1252', '1287', '1317', '1341') THEN 'federal'
    WHEN natureza IN ('1023', '1058', '1082', '1112', '1147', '1171', '1236', '1260', '1295', '1325') THEN 'estadual'
    WHEN natureza IN ('1031', '1066', '1120', '1155', '1180', '1244', '1279', '1309', '1333') THEN 'municipal'
    ELSE 'nao_classificado'
END"""

SALARIO = "CASE WHEN try_cast(rem_media AS DOUBLE) > 0 THEN try_cast(rem_media AS DOUBLE) END"

SALARIO_HORA = f"""CASE WHEN try_cast(horas AS DOUBLE) > 0
    THEN ({SALARIO}) / (try_cast(horas AS DOUBLE) * 52 / 12) END"""

TEMPO_MESES = "try_cast(tempo_meses AS DOUBLE)"

ESCOLARIDADE = """CASE escolaridade
    WHEN '1' THEN 'Analfabeto'
    WHEN '2' THEN 'Até o 5º ano incompleto'
    WHEN '3' THEN '5º ano completo'
    WHEN '4' THEN '6º ao 9º ano incompleto'
    WHEN '5' THEN 'Fundamental completo'
    WHEN '6' THEN 'Médio incompleto'
    WHEN '7' THEN 'Médio completo'
    WHEN '8' THEN 'Superior incompleto'
    WHEN '9' THEN 'Superior completo'
    WHEN '10' THEN 'Mestrado'
    WHEN '11' THEN 'Doutorado'
    ELSE 'ignorada'
END"""

# Vínculos analisados: cada regra conta um motivo de saída, sem sobreposição
# coalesce: a regra responde sempre verdadeiro ou falso, mesmo com o campo nulo
ATIVO = "coalesce(ativo_3112, '') = '1'"
NAO_ABANDONADO = "coalesce(ativo_3112, '') <> '1' OR coalesce(vinculo_abandonado, '') = '0'"

# Colunas da silver, sobre a bronze já com a coluna grupo
SILVER_COLUNAS = [
    "ano", "municipio", "tipo_vinculo", "natureza", "cbo", "categoria",
    "try_cast(idade AS INT) AS idade",
    "ativo_3112", "vinculo_abandonado", "grupo",
    f"{ESFERA} AS esfera",
    f"{ESCOLARIDADE} AS escolaridade",
    f"{SALARIO} AS salario",
    f"{SALARIO_HORA} AS salario_hora",
    "try_cast(horas AS DOUBLE) AS horas",
    f"{TEMPO_MESES} AS tempo_meses",
]

# Regras de qualidade sobre as colunas da silver: as de descarte tiram a linha, as de aviso só contam
REGRAS_DESCARTE = {"ativo_em_31_12": ATIVO, "nao_abandonado": NAO_ABANDONADO}
REGRAS_AVISO = {
    "salario_preenchido": "salario IS NOT NULL",
    "grupo_conhecido": "grupo <> 'outros'",
    "esfera_classificada": "esfera <> 'nao_classificado'",
    "escolaridade_conhecida": "escolaridade <> 'ignorada'",
}

AVISO_SALARIO_HORA = ("Salário por hora pouco confiável em mestrado e doutorado: "
                      "há muitos professores com poucas horas contratadas.")

# tempo_casa: 'ate_36_meses' está contido em 'todos'; cada nível somado fica dentro de um só
# origem: tabela já com grupo, esfera, escolaridade traduzida e medidas numéricas
GOLD = """SELECT
    ano,
    tempo_casa,
    grupo,
    CASE WHEN GROUPING(escolaridade) = 1 THEN 'todas' ELSE escolaridade END AS escolaridade,
    CASE WHEN GROUPING(esfera) = 1 THEN 'todas' ELSE esfera END AS esfera,
    count(*) AS vinculos,
    count(salario) AS com_salario,
    round(CAST(count(*) - count(salario) AS DOUBLE) * 100 / count(*), 1) AS pct_sem_salario,
    median(salario) AS salario,
    median(salario_hora) AS salario_hora,
    median(tempo_meses) AS tempo_meses,
    CASE WHEN escolaridade IN ('Mestrado', 'Doutorado') THEN '""" + AVISO_SALARIO_HORA + """' END AS aviso_salario_hora
FROM (
    SELECT 'todos' AS tempo_casa, * FROM {origem} WHERE municipio LIKE '33%'
    UNION ALL
    SELECT 'ate_36_meses' AS tempo_casa, * FROM {origem} WHERE municipio LIKE '33%' AND tempo_meses <= 36
) AS base
GROUP BY GROUPING SETS (
    (ano, tempo_casa, grupo, escolaridade, esfera),
    (ano, tempo_casa, grupo, escolaridade),
    (ano, tempo_casa, grupo, esfera),
    (ano, tempo_casa, grupo)
)"""


# ---- fase B ----
COMECOU_ANO = "try_cast(mes_admissao AS INT) = 0"
# fora só o CLT por prazo determinado; estatutários entram, senão a comparação fica sem servidor
PRAZO_INDETERMINADO = "coalesce(tipo_vinculo, '') NOT IN ('60', '65', '70', '75')"
# meses de casa em 1º de janeiro: desconta os meses de 2025 (até a saída, ou 12 para quem ficou)
TEMPO_1JAN = f"""({TEMPO_MESES}) - CASE WHEN {ATIVO} THEN 12 ELSE try_cast(mes_desligamento AS INT) END"""
# até 1 mês negativo é arredondamento da RAIS (vale 0); além disso o tempo é incoerente
FAIXA_TEMPO_1JAN = f"""CASE WHEN ({TEMPO_1JAN}) IS NULL OR ({TEMPO_1JAN}) < -1 THEN 'nao_informado'
    WHEN ({TEMPO_1JAN}) <= 36 THEN 'ate_36' ELSE 'mais_de_36' END"""

# Códigos de desligamento do dicionário: 11 é iniciativa do empregador, 21 é do empregado
_MOTIVOS = {
    "nao_saiu": (0,), "sem_justa_causa": (11,), "justa_causa": (10,), "pediu": (20, 21), "acordo": (90,),
    "fim_contrato": (12,), "empresa_encerrou": (24,), "morte_empregador": (65,),
    "nao_e_perda": (22, 30, 31, 32, 33, 34, 35, 36, 40),
    "aposentadoria_ou_morte": (50, 60, 62, 63, 64, *range(70, 77), *range(78, 83)),
}
MOTIVO_GRUPO = "CASE " + " ".join(
    f"WHEN try_cast(motivo AS INT) IN ({', '.join(map(str, codigos))}) THEN '{grupo}'"
    for grupo, codigos in _MOTIVOS.items()) + " ELSE 'desconhecido' END"

_SUPERIOR, _MEDIO = ("Superior completo",), ("Médio completo",)
# profissão: (escolaridades, famílias CBO de 4 dígitos, ocupações de 6 dígitos)
PROFISSOES = {
    "Professor da educação básica": (_SUPERIOR, "2311 2312 2313 2321 2392", "331105 331205"),
    "Professor universitário": (("Superior completo", "Mestrado", "Doutorado"),
                                "2341 2342 2343 2344 2345 2346 2347 2348 2349", ""),
    "Enfermeiro": (_SUPERIOR, "2235", ""),
    "Técnico de enfermagem": (_MEDIO, "", "322205 322210 322215 322220 322245"),
    "Médico": (_SUPERIOR, "2231 2251 2252 2253", ""),
    "Dentista": (_SUPERIOR, "2232", ""),
    "Psicólogo": (_SUPERIOR, "2515", ""),
    "Assistente social": (_SUPERIOR, "", "251605"),
    "Advogado": (_SUPERIOR, "2410", ""),
    "Contador": (_SUPERIOR, "", "252210"),
    "Engenheiro civil": (_SUPERIOR, "2142", ""),
    "Analista de TI": (_SUPERIOR, "2124", ""),
    "Técnico de TI": (_MEDIO, "", "317105 317110 317120 317205 317210"),
    "Assistente administrativo": (_MEDIO, "", "411010"),
    "Motorista": (_MEDIO, "", "782305 782310 782405 782410 782415 782510 782515"),
}


def _lista(valores) -> str:
    return "(" + ", ".join(f"'{v}'" for v in valores) + ")"


PROFISSAO = "CASE " + " ".join(
    (f"WHEN length(trim(cbo)) = 6 AND substr(trim(cbo), 1, 4) IN {_lista(familias.split())} THEN '{nome}' " if familias else "")
    + (f"WHEN trim(cbo) IN {_lista(codigos.split())} THEN '{nome}'" if codigos else "")
    for nome, (_, familias, codigos) in PROFISSOES.items()) + " END"
ESCOLARIDADE_DA_PROFISSAO = " OR ".join(
    f"(profissao = '{nome}' AND escolaridade IN {_lista(escolaridades)})"
    for nome, (escolaridades, _, _) in PROFISSOES.items())


def comentario_gold(origem: str) -> str:
    """Comentário da gold: só o arquivo completo dispensa o aviso de amostra."""
    base = ("RAIS 2025, RJ. Uma linha por ano, tempo_casa, grupo, escolaridade e esfera; 'todas' é o nível somado. "
            "tempo_casa é o tempo no emprego atual em 31/12: 'todos' ou 'ate_36_meses'. "
            "'ate_36_meses' está contido em 'todos': nunca somar os dois, filtrar sempre um. "
            + AVISO_SALARIO_HORA)
    if origem.rstrip("/").endswith(("/completo", "/brasil")):
        return base + " Calculada sobre o arquivo completo."
    return "ATENÇÃO: números da AMOSTRA, não são resultado. " + base
