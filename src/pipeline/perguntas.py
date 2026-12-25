"""Consultas da fase B: só SQL, o mesmo no DuckDB (PC) e no Spark (pipeline)."""
import regras

# estrela: um vínculo analisado por linha
FATO_VINCULOS = f"""SELECT ano, uf, municipio, faixa, grupo, esfera, escolaridade, cbo,
    {regras.PROFISSAO} AS profissao, coalesce(tempo_meses <= 36, false) AS ate_36, salario, salario_hora,
    horas, CASE WHEN idade IS NULL THEN 'não informada' WHEN idade <= 29 THEN 'até 29' WHEN idade <= 39 THEN '30 a 39'
        WHEN idade <= 49 THEN '40 a 49' ELSE '50 ou mais' END AS faixa_idade
FROM (
    SELECT s.ano, substr(trim(s.municipio), 1, 2) AS uf, trim(s.municipio) AS municipio,
        coalesce(d.faixa, 'não informado') AS faixa, s.grupo, s.esfera, s.escolaridade, trim(s.cbo) AS cbo,
        s.tempo_meses, s.salario, s.salario_hora, s.horas, s.idade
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


def _resumo(dimensoes: str, filtro: str) -> str:
    """Vínculos iguais viram uma linha com a contagem n, antes de qualquer cruzamento ou mediana."""
    return f"(SELECT {dimensoes}, count(*) AS n FROM {{fato}} WHERE {filtro} GROUP BY {dimensoes}) AS resumo"


def comparar(base: str, chaves: str, idade: bool = False) -> str:
    """Salário do servidor x privado por recorte, na conta direta e na ajustada.

    base devolve: as chaves, lado ('servidor' ou 'privado'), celula, valor (pode ser nulo) e n (vínculos iguais).
    Na ajustada, cada privado pesa (servidores da célula) / (privados da célula), só entre quem tem valor.
    idade=True: base traz também faixa_idade e sai uma terceira conta, com o privado na distribuição de lugar E
    idade do servidor. É teste de robustez: não entra no resultado.
    Mediana ponderada: média entre o menor valor com acumulado >= 0,5 e o menor com acumulado > 0,5;
    com pesos iguais dá o mesmo que median().
    """
    lados = ("servidor", "privado")
    contagens = ", ".join(
        f"sum(CASE WHEN lado = '{l}' THEN n ELSE 0 END) AS vinculos_{l}, "
        f"sum(CASE WHEN lado = '{l}' AND valor IS NOT NULL THEN n ELSE 0 END) AS com_{l}" for l in lados)
    mediana = lambda serie: f"max(CASE WHEN serie = '{serie}' THEN mediana END)"
    contas = [("", "ajustado", "celula")] + ([("_idade", "idade", "celula, faixa_idade")] if idade else [])
    finas = "celula, faixa_idade" if idade else "celula"
    celulas = "".join(f"""
cel{s} AS (SELECT {chaves}, {cel}, sum(CASE WHEN lado = 'servidor' THEN n ELSE 0 END) AS s,
        sum(CASE WHEN lado = 'privado' THEN n ELSE 0 END) AS p
    FROM v WHERE valor IS NOT NULL GROUP BY {chaves}, {cel}),
cob{s} AS (SELECT {chaves}, CAST(sum(CASE WHEN p > 0 THEN s ELSE 0 END) AS DOUBLE) / nullif(sum(s), 0) AS cobertura{s}
    FROM cel{s} GROUP BY {chaves}),""" for s, _, cel in contas)
    repesados = "".join(f"""
    UNION ALL
    SELECT {chaves}, '{serie}' AS serie, valor, sum(n * (CAST(s AS DOUBLE) / p)) AS peso
    FROM v JOIN cel{s} USING ({chaves}, {cel})
    WHERE lado = 'privado' AND valor IS NOT NULL AND s > 0 GROUP BY {chaves}, valor""" for s, serie, cel in contas)
    medianas = ", ".join(f"{mediana(serie)} AS salario_privado_{serie}" for _, serie, _ in contas)
    extras = (", salario_privado_idade, cobertura_idade, "
              "(salario_servidor / salario_privado_idade - 1) * 100 AS diferenca_idade") if idade else ""
    juntas = "".join(f" LEFT JOIN cob{s} USING ({chaves})" for s, _, _ in contas)
    return f"""WITH base AS ({base}),
v AS (SELECT {chaves}, lado, {finas}, valor, CAST(sum(n) AS BIGINT) AS n
    FROM base GROUP BY {chaves}, lado, {finas}, valor),
tot AS (SELECT {chaves}, {contagens} FROM v GROUP BY {chaves}),{celulas}
pontos AS (
    SELECT {chaves}, lado AS serie, valor, CAST(sum(n) AS DOUBLE) AS peso
    FROM v WHERE valor IS NOT NULL GROUP BY {chaves}, lado, valor{repesados}),
acum AS (SELECT {chaves}, serie, valor,
        sum(peso) OVER (PARTITION BY {chaves}, serie ORDER BY valor)
        / sum(peso) OVER (PARTITION BY {chaves}, serie) AS c
    FROM pontos),
med AS (SELECT {chaves}, serie,
        (min(CASE WHEN c >= 0.5 - 1e-9 THEN valor END) + min(CASE WHEN c > 0.5 + 1e-9 THEN valor END)) / 2 AS mediana
    FROM acum GROUP BY {chaves}, serie),
por_lado AS (SELECT {chaves}, {mediana('servidor')} AS salario_servidor, {mediana('privado')} AS salario_privado,
        {medianas} FROM med GROUP BY {chaves})
SELECT {chaves}, vinculos_servidor, vinculos_privado, com_servidor, com_privado, cobertura,
    salario_servidor, salario_privado, salario_privado_ajustado{extras}
FROM tot{juntas} LEFT JOIN por_lado USING ({chaves})"""


def classificar(comparacao: str) -> str:
    """Ganha, empata ou perde só quando a conta direta e a ajustada concordam. Empate: -5% a +5%, sem arredondar."""
    def resultado(d):
        return (f"CASE WHEN {d} IS NULL THEN NULL WHEN {d} > 5 + 1e-9 THEN 'ganha' "
                f"WHEN {d} < -5 - 1e-9 THEN 'perde' ELSE 'empata' END")
    falta = lambda l: f"(vinculos_{l} > 0 AND CAST(vinculos_{l} - com_{l} AS DOUBLE) / vinculos_{l} > 0.2)"
    poucos = "(com_servidor < 100 OR com_privado < 100)"
    difere = "coalesce(resultado_direto, '') <> coalesce(resultado_ajustado, '')"
    baixa = "coalesce(cobertura, 0) < 0.9"
    return f"""SELECT *,
    CASE WHEN marcado_salario THEN 'salario_faltando' WHEN poucos_dados OR {baixa} OR {difere} THEN 'depende'
        ELSE resultado_direto END AS resultado,
    CASE WHEN marcado_salario THEN NULL WHEN poucos_dados THEN 'poucos salários'
        WHEN {baixa} THEN 'cobertura abaixo de 90%' WHEN {difere} THEN 'conta direta e ajustada discordam' END AS motivo
FROM (
    SELECT *, {resultado('diferenca')} AS resultado_direto, {resultado('diferenca_ajustada')} AS resultado_ajustado
    FROM (
        SELECT *, (salario_servidor / salario_privado - 1) * 100 AS diferenca,
            (salario_servidor / salario_privado_ajustado - 1) * 100 AS diferenca_ajustada,
            {falta('servidor')} OR {falta('privado')} AS marcado_salario, {poucos} AS poucos_dados
        FROM ({comparacao}) AS c
    ) AS d
) AS r"""


_LADO = "CASE WHEN grupo = 'celetista_privado' THEN 'privado' ELSE 'servidor' END AS lado"
_ESCOLARIDADES = "escolaridade IN ('Médio completo', 'Superior completo')"
_TEMPOS = "(VALUES ('todos'), ('ate_36_meses')) AS t(tempo_casa)"
_NO_TEMPO = "(t.tempo_casa = 'todos' OR ate_36)"

# B1: servidor municipal x CLT privado do mesmo estado; a célula do ajuste é a faixa de população
_R1 = _resumo("uf, faixa, faixa_idade, grupo, esfera, escolaridade, ate_36, salario",
              f"uf NOT IN ('53', '99') AND {_ESCOLARIDADES} AND (grupo = 'celetista_privado' "
              "OR (esfera = 'municipal' AND grupo IN ('servidor', 'celetista_publico')))")
_B1 = classificar(comparar(f"""SELECT uf, escolaridade, t.tempo_casa, c.clt, {_LADO}, faixa AS celula, faixa_idade,
        salario AS valor, n
    FROM {_R1} CROSS JOIN {_TEMPOS} CROSS JOIN (VALUES ('sem'), ('com')) AS c(clt)
    WHERE {_NO_TEMPO} AND (c.clt = 'com' OR grupo <> 'celetista_publico')""",
    "uf, escolaridade, tempo_casa, clt", idade=True))

B1_ESTADOS = f"""WITH todas AS ({_B1}),
peso AS (SELECT uf, CAST(sum(CASE WHEN grupo = 'celetista_publico' THEN 1 ELSE 0 END) AS DOUBLE) * 100 / count(*) AS peso_clt
    FROM {{fato}} WHERE esfera = 'municipal' AND grupo IN ('servidor', 'celetista_publico') GROUP BY uf)
SELECT uf, escolaridade, tempo_casa, s.vinculos_servidor, s.vinculos_privado, s.salario_servidor, s.salario_privado,
    s.diferenca, s.salario_privado_ajustado, s.diferenca_ajustada, s.cobertura, s.resultado_direto,
    s.resultado_ajustado, s.resultado, s.motivo, s.marcado_salario, s.poucos_dados,
    s.salario_privado_idade, s.diferenca_idade, s.cobertura_idade, c.diferenca_idade AS diferenca_idade_com_clt,
    c.salario_servidor AS salario_com_clt, c.diferenca AS diferenca_com_clt,
    c.diferenca_ajustada AS diferenca_ajustada_com_clt, c.resultado AS resultado_com_clt,
    peso.peso_clt, coalesce(peso.peso_clt > 30, false) AS marcado_clt
FROM (SELECT * FROM todas WHERE clt = 'sem') AS s
JOIN (SELECT * FROM todas WHERE clt = 'com') AS c USING (uf, escolaridade, tempo_casa)
LEFT JOIN peso USING (uf)"""


# B2: até 36 meses, por esfera; a célula do ajuste é UF x faixa. sem_df tira o DF dos dois lados
_R2 = _resumo("profissao, escolaridade, uf, faixa, faixa_idade, grupo, esfera, salario, salario_hora",
              f"profissao IS NOT NULL AND ate_36 AND ({regras.ESCOLARIDADE_DA_PROFISSAO}) "
              "AND grupo IN ('servidor', 'celetista_privado')")
_B2 = classificar(comparar(f"""SELECT profissao, escolaridade, e.esfera_b2, m.medida, a.abrangencia, {_LADO},
        concat(uf, '|', faixa) AS celula, faixa_idade,
        CASE WHEN m.medida = 'mensal' THEN salario ELSE salario_hora END AS valor, n
    FROM {_R2}
    CROSS JOIN (VALUES ('municipal'), ('estadual'), ('federal'), ('todas')) AS e(esfera_b2)
    CROSS JOIN (VALUES ('mensal'), ('hora')) AS m(medida)
    CROSS JOIN (VALUES ('com_df'), ('sem_df')) AS a(abrangencia)
    WHERE (a.abrangencia = 'com_df' OR uf <> '53')
        AND (grupo = 'celetista_privado' OR e.esfera_b2 = 'todas' OR esfera = e.esfera_b2)""",
    "profissao, escolaridade, esfera_b2, medida, abrangencia", idade=True))

# horas contratadas por semana, até 36 meses. "Muito horista": mais de 25% dos privados com menos de 20 h
_HORAS = f"""SELECT profissao, escolaridade, e.esfera_b2,
        median(CASE WHEN grupo = 'servidor' THEN horas END) AS horas_servidor,
        median(CASE WHEN grupo = 'celetista_privado' THEN horas END) AS horas_privado,
        CAST(sum(CASE WHEN grupo = 'celetista_privado' AND horas < 20 THEN 1 ELSE 0 END) AS DOUBLE) * 100
            / nullif(sum(CASE WHEN grupo = 'celetista_privado' THEN 1 ELSE 0 END), 0) AS pct_privado_menos_20h
    FROM {{fato}}
    CROSS JOIN (VALUES ('municipal'), ('estadual'), ('federal'), ('todas')) AS e(esfera_b2)
    WHERE profissao IS NOT NULL AND ate_36 AND ({regras.ESCOLARIDADE_DA_PROFISSAO})
        AND (grupo = 'celetista_privado' OR (grupo = 'servidor' AND (e.esfera_b2 = 'todas' OR esfera = e.esfera_b2)))
    GROUP BY profissao, escolaridade, e.esfera_b2"""

_MUDA_SEM_DF = "(c.esfera_b2 = 'federal' AND c.resultado <> coalesce(s.resultado, 'depende'))"
B2_PROFISSOES = f"""WITH todas AS ({_B2}),
horas AS ({_HORAS})
SELECT profissao, escolaridade, c.esfera_b2 AS esfera, medida, h.horas_servidor, h.horas_privado,
    h.pct_privado_menos_20h, coalesce(h.pct_privado_menos_20h > 25, false) AS marcado_horista,
    c.salario_privado_idade, c.diferenca_idade, c.cobertura_idade, s.diferenca_idade AS diferenca_idade_sem_df, c.vinculos_servidor, c.vinculos_privado,
    c.salario_servidor, c.salario_privado, c.diferenca, c.salario_privado_ajustado, c.diferenca_ajustada,
    c.cobertura, c.resultado_direto, c.resultado_ajustado,
    CASE WHEN {_MUDA_SEM_DF} THEN 'depende' ELSE c.resultado END AS resultado,
    CASE WHEN {_MUDA_SEM_DF} AND (s.resultado IS NULL OR s.motivo = 'poucos salários') THEN 'poucos salários sem o DF'
        WHEN {_MUDA_SEM_DF} THEN 'muda sem o DF' ELSE c.motivo END AS motivo,
    c.marcado_salario, s.diferenca AS diferenca_sem_df, s.diferenca_ajustada AS diferenca_ajustada_sem_df,
    s.resultado AS resultado_sem_df
FROM (SELECT * FROM todas WHERE abrangencia = 'com_df' AND NOT poucos_dados) AS c
LEFT JOIN (SELECT * FROM todas WHERE abrangencia = 'sem_df') AS s USING (profissao, escolaridade, esfera_b2, medida)
LEFT JOIN horas AS h USING (profissao, escolaridade, esfera_b2)"""


# B3. "pico": município e mês com mais de 100 servidores no código 11 e mais de 5% dos servidores dali
PICOS = """WITH servidores AS (
    SELECT municipio, sum(vinculos) AS n FROM {deslig} WHERE grupo = 'servidor' AND NOT abandonado GROUP BY municipio),
meses AS (
    SELECT municipio, mes_desligamento, sum(vinculos) AS dispensas FROM {deslig}
    WHERE grupo = 'servidor' AND motivo_grupo = 'sem_justa_causa' GROUP BY municipio, mes_desligamento)
SELECT municipio, mes_desligamento, dispensas, n AS servidores
FROM meses JOIN servidores USING (municipio) WHERE dispensas > 100 AND dispensas > 0.05 * n"""

_REC = "tempo_casa, grupo, esfera, escolaridade, contrato, variante"
B3_DESLIGAMENTOS = f"""WITH picos AS ({PICOS}),
linhas AS (
    SELECT uf, grupo, esfera, escolaridade, indeterminado, faixa_tempo_1jan, motivo_grupo, abandonado,
        p.municipio IS NOT NULL AS no_pico, sum(vinculos) AS vinculos
    FROM {{deslig}} AS d LEFT JOIN picos AS p ON d.municipio = p.municipio AND d.mes_desligamento = p.mes_desligamento
        AND d.grupo = 'servidor' AND d.motivo_grupo = 'sem_justa_causa'
    WHERE grupo IN ('celetista_privado', 'celetista_publico', 'comissionado', 'temporario_publico', 'servidor')
    GROUP BY uf, grupo, esfera, escolaridade, indeterminado, faixa_tempo_1jan, motivo_grupo, abandonado,
        p.municipio IS NOT NULL),
cruzado AS (
    SELECT t.tempo_casa, grupo, CASE WHEN e.nivel = 'todas' THEN 'todas' ELSE esfera END AS esfera,
        CASE WHEN s.nivel = 'todas' THEN 'todas' ELSE escolaridade END AS escolaridade,
        c.contrato, v.variante, motivo_grupo AS grupo_motivo, vinculos
    FROM linhas
    CROSS JOIN {_TEMPOS}
    CROSS JOIN (VALUES ('propria'), ('todas')) AS e(nivel)
    CROSS JOIN (VALUES ('propria'), ('todas')) AS s(nivel)
    CROSS JOIN (VALUES ('principal'), ('com_determinado')) AS c(contrato)
    CROSS JOIN (VALUES ('principal'), ('com_abandonados'), ('sem_picos'), ('sem_df')) AS v(variante)
    WHERE (t.tempo_casa = 'todos' OR faixa_tempo_1jan = 'ate_36')
        AND (e.nivel = 'propria' OR grupo <> 'celetista_privado')
        AND (s.nivel = 'todas' OR {_ESCOLARIDADES})
        AND (c.contrato = 'com_determinado' OR indeterminado)
        AND (v.variante = 'com_abandonados' OR NOT abandonado)
        AND (v.variante <> 'sem_picos' OR NOT no_pico)
        AND (v.variante <> 'sem_df' OR uf <> '53')),
somado AS (SELECT {_REC}, grupo_motivo, sum(vinculos) AS saidas FROM cruzado GROUP BY {_REC}, grupo_motivo),
taxa AS (
    SELECT {_REC}, sum(saidas) AS comecaram,
        CAST(sum(CASE WHEN grupo_motivo IN ('sem_justa_causa', 'justa_causa') THEN saidas ELSE 0 END) AS DOUBLE)
        / sum(saidas) AS dispensados
    FROM somado GROUP BY {_REC}),
ordem AS (
    SELECT s.esfera, s.escolaridade, s.contrato, s.variante, s.tempo_casa,
        sign(p.dispensados - s.dispensados) AS sinal
    FROM taxa AS s JOIN taxa AS p USING (tempo_casa, escolaridade, contrato, variante)
    WHERE s.grupo = 'servidor' AND p.grupo = 'celetista_privado'),
vale AS (
    SELECT 'servidor' AS grupo, esfera, escolaridade, contrato, variante,
        count(*) = 2 AND min(sinal) = max(sinal) AS vale_nos_recem_chegados
    FROM ordem GROUP BY esfera, escolaridade, contrato, variante)
SELECT {_REC}, grupo_motivo, saidas, comecaram, vale_nos_recem_chegados
FROM somado JOIN taxa USING ({_REC})
LEFT JOIN vale USING (grupo, esfera, escolaridade, contrato, variante)"""


# B4: prefeitura x CLT privado por faixa de população; a célula do ajuste é a UF.
# O DF não tem prefeitura e fica fora dos dois lados.
_R4 = _resumo("uf, faixa, grupo, escolaridade, ate_36, salario",
              f"uf NOT IN ('53', '99') AND faixa <> 'não informado' AND {_ESCOLARIDADES} "
              "AND (grupo = 'celetista_privado' OR (grupo = 'servidor' AND esfera = 'municipal'))")
_B4 = classificar(comparar(f"""SELECT faixa, escolaridade, t.tempo_casa, {_LADO}, uf AS celula, salario AS valor, n
    FROM {_R4} CROSS JOIN {_TEMPOS}
    WHERE {_NO_TEMPO}""",
    "faixa, escolaridade, tempo_casa"))

_PARTES = ", ".join(
    f"CAST(sum(CASE WHEN esfera = 'municipal' AND grupo = '{grupo}' THEN 1 ELSE 0 END) AS DOUBLE) * 100 / count(*) AS parte_{nome}"
    for nome, grupo in [("efetivos", "servidor"), ("comissionados", "comissionado"),
                        ("temporarios", "temporario_publico"), ("clt", "celetista_publico")])
B4_CIDADES = f"""WITH comparacao AS ({_B4}),
partes AS (SELECT faixa, {_PARTES} FROM {{fato}}
    WHERE uf NOT IN ('53', '99') AND faixa <> 'não informado' GROUP BY faixa)
SELECT faixa, escolaridade, tempo_casa, vinculos_servidor, vinculos_privado, salario_servidor, salario_privado,
    diferenca, salario_privado_ajustado, diferenca_ajustada, cobertura, resultado_direto, resultado_ajustado,
    resultado, motivo, marcado_salario, poucos_dados,
    parte_efetivos, parte_comissionados, parte_temporarios, parte_clt
FROM comparacao JOIN partes USING (faixa)"""


# B3 no plano federal, alcance nacional: cada grupo contra o privado, com e sem o DF
_TAXA = """SELECT tempo_casa, escolaridade, grupo, esfera, variante,
        100.0 * sum(CASE WHEN grupo_motivo IN ('sem_justa_causa', 'justa_causa') THEN saidas ELSE 0 END)
        / max(comecaram) AS taxa
    FROM {b3} WHERE contrato = 'principal' AND variante IN ('principal', 'sem_df')
        AND (esfera = 'federal' OR grupo = 'celetista_privado')
    GROUP BY tempo_casa, escolaridade, grupo, esfera, variante"""
B3_FEDERAL = f"""WITH t AS ({_TAXA}),
lados AS (
    SELECT g.tempo_casa, g.escolaridade, g.grupo,
        max(CASE WHEN g.variante = 'principal' THEN g.taxa END) AS com_df,
        max(CASE WHEN g.variante = 'principal' THEN p.taxa END) AS privado_com_df,
        max(CASE WHEN g.variante = 'sem_df' THEN g.taxa END) AS sem_df,
        max(CASE WHEN g.variante = 'sem_df' THEN p.taxa END) AS privado_sem_df
    FROM t AS g JOIN t AS p USING (tempo_casa, escolaridade, variante)
    WHERE g.esfera = 'federal' AND p.grupo = 'celetista_privado'
    GROUP BY g.tempo_casa, g.escolaridade, g.grupo)
SELECT *, CASE WHEN sem_df IS NULL OR sign(com_df - privado_com_df) <> sign(sem_df - privado_sem_df)
        THEN 'depende da comparação'
        WHEN com_df > privado_com_df THEN 'mais que o privado' ELSE 'menos que o privado' END AS resultado
FROM lados"""


# B0: o Brasil por esfera, até 36 meses. Mesmas regras da B2, sem recorte de profissão
_R0 = _resumo("escolaridade, uf, faixa, faixa_idade, grupo, esfera, salario",
              f"ate_36 AND {_ESCOLARIDADES} AND grupo IN ('servidor', 'celetista_privado')")
_B0 = classificar(comparar(f"""SELECT escolaridade, e.esfera_b0, a.abrangencia, {_LADO},
        concat(uf, '|', faixa) AS celula, faixa_idade, salario AS valor, n
    FROM {_R0}
    CROSS JOIN (VALUES ('municipal'), ('estadual'), ('federal')) AS e(esfera_b0)
    CROSS JOIN (VALUES ('com_df'), ('sem_df')) AS a(abrangencia)
    WHERE (a.abrangencia = 'com_df' OR uf <> '53') AND (grupo = 'celetista_privado' OR esfera = e.esfera_b0)""",
    "escolaridade, esfera_b0, abrangencia", idade=True))

_MUDA_B0 = "(c.esfera_b0 = 'federal' AND c.resultado <> coalesce(s.resultado, 'depende'))"
B0_BRASIL = f"""WITH todas AS ({_B0})
SELECT escolaridade, c.esfera_b0 AS esfera, c.vinculos_servidor, c.vinculos_privado, c.salario_servidor,
    c.salario_privado, c.diferenca, c.salario_privado_ajustado, c.diferenca_ajustada, c.cobertura,
    c.salario_privado_idade, c.diferenca_idade, c.cobertura_idade,
    CASE WHEN {_MUDA_B0} THEN 'depende' ELSE c.resultado END AS resultado,
    CASE WHEN {_MUDA_B0} THEN 'muda sem o DF' ELSE c.motivo END AS motivo,
    s.vinculos_servidor AS vinculos_servidor_sem_df, s.diferenca AS diferenca_sem_df,
    s.diferenca_ajustada AS diferenca_ajustada_sem_df, s.diferenca_idade AS diferenca_idade_sem_df,
    s.resultado AS resultado_sem_df
FROM (SELECT * FROM todas WHERE abrangencia = 'com_df' AND vinculos_servidor > 0) AS c
LEFT JOIN (SELECT * FROM todas WHERE abrangencia = 'sem_df') AS s USING (escolaridade, esfera_b0)"""
