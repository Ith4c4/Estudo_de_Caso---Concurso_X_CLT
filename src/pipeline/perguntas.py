"""Consultas da fase B: só SQL, o mesmo no DuckDB (PC) e no Spark (pipeline)."""
import regras

# estrela: um vínculo analisado por linha
FATO_VINCULOS = f"""SELECT ano, uf, municipio, faixa, grupo, esfera, escolaridade, cbo,
    {regras.PROFISSAO} AS profissao, coalesce(tempo_meses <= 36, false) AS ate_36, salario, salario_hora
FROM (
    SELECT s.ano, substr(trim(s.municipio), 1, 2) AS uf, trim(s.municipio) AS municipio,
        coalesce(d.faixa, 'não informado') AS faixa, s.grupo, s.esfera, s.escolaridade, trim(s.cbo) AS cbo,
        s.tempo_meses, s.salario, s.salario_hora
    FROM {{silver}} AS s LEFT JOIN {{dim}} AS d ON trim(s.municipio) = d.municipio
) AS x"""

# B3: quem começou o ano empregado, sobre a bronze classificada, antes do filtro de ativos
_CHAVES_DESLIG = ("uf, municipio, grupo, esfera, escolaridade, indeterminado, faixa_tempo_1jan, "
                  "motivo_grupo, mes_desligamento, abandonado")
FATO_DESLIGAMENTOS = f"""SELECT {_CHAVES_DESLIG}, count(*) AS vinculos
FROM (
    SELECT substr(trim(municipio), 1, 2) AS uf, trim(municipio) AS municipio, grupo,
        {regras.ESFERA} AS esfera, {regras.ESCOLARIDADE} AS escolaridade,
        {regras.PRAZO_INDETERMINADO} AS indeterminado, {regras.FAIXA_TEMPO_1JAN} AS faixa_tempo_1jan,
        {regras.MOTIVO_GRUPO} AS motivo_grupo, try_cast(mes_desligamento AS INT) AS mes_desligamento,
        NOT ({regras.NAO_ABANDONADO}) AS abandonado
    FROM {{classificada}}
    WHERE {regras.COMECOU_ANO}
) AS x
GROUP BY {_CHAVES_DESLIG}"""

DIM_OCUPACAO = "SELECT DISTINCT cbo, coalesce(profissao, 'não informado') AS profissao FROM {fato}"
DIM_ESCOLARIDADE = "SELECT DISTINCT escolaridade FROM {fato}"
DIM_GRUPO = "SELECT DISTINCT grupo, esfera FROM {fato}"
