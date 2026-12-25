"""Regras de classificação, testadas no DuckDB com linhas inventadas."""
import duckdb
import pytest

import regras

PADRAO = {"tipo_vinculo": "10", "natureza": "2062", "cbo": "411005", "escolaridade": "7",
          "rem_media": "2000.00", "horas": "44", "tempo_meses": "10.0",
          "ativo_3112": "1", "vinculo_abandonado": "0", "categoria": "101"}


def aplicar(**campos):
    """Cria uma linha inventada e devolve o que cada regra responde sobre ela."""
    linha = PADRAO | campos
    colunas = ", ".join(f"? AS {nome}" for nome in linha)
    sql = f"""
        WITH base AS (SELECT {colunas}),
        grupos AS (SELECT *, {regras.GRUPO} AS grupo FROM base)
        SELECT grupo, {regras.ESFERA} AS esfera, {regras.SALARIO} AS salario,
               {regras.SALARIO_HORA} AS salario_hora, {regras.TEMPO_MESES} AS tempo,
               {regras.ESCOLARIDADE} AS escolaridade_nome,
               {regras.ATIVO} AS ativo, {regras.NAO_ABANDONADO} AS nao_abandonado
        FROM grupos
    """
    cursor = duckdb.execute(sql, list(linha.values()))
    nomes = [d[0] for d in cursor.description]
    return dict(zip(nomes, cursor.fetchone()))


def grupo_e_esfera(tipo, natureza, cbo="411005", categoria="101"):
    r = aplicar(tipo_vinculo=tipo, natureza=natureza, cbo=cbo, categoria=categoria)
    return r["grupo"], r["esfera"]


def test_servidor_municipal():
    assert grupo_e_esfera("30", "1244", "225125") == ("servidor", "municipal")


@pytest.mark.parametrize("cbo", ["21105", "021105", "10305", "31205"])
def test_militar_com_ou_sem_zero_inicial(cbo):
    assert grupo_e_esfera("30", "1023", cbo, "307") == ("militar", "estadual")


def test_militar_das_forcas_armadas():
    assert grupo_e_esfera("30", "1015", "10305", "314") == ("militar", "federal")


@pytest.mark.parametrize("tipo", ["30", "31", "35", "96", "10"])
@pytest.mark.parametrize("categoria", ["309", "410", ""])
def test_cbo_militar_sem_categoria_nao_e_militar_nem_servidor(tipo, categoria):
    assert grupo_e_esfera(tipo, "1023", "21210", categoria) == ("militar_nao_confirmado", "estadual")


def test_categoria_militar_sem_cbo_e_militar_nao_confirmado():
    assert grupo_e_esfera("30", "1023", "411005", "307")[0] == "militar_nao_confirmado"


@pytest.mark.parametrize("cbo", ["", "-1", "0000-1", "000000", "{ñ class}"])
def test_cbo_ignorada_nao_vira_militar(cbo):
    assert grupo_e_esfera("30", "1023", cbo)[0] == "servidor"


@pytest.mark.parametrize("tipo", ["30", "31"])
def test_efetivo_cedido_fica_em_grupo_proprio(tipo):
    assert grupo_e_esfera(tipo, "1023", categoria="410") == ("servidor_cedido", "estadual")


@pytest.mark.parametrize("tipo, natureza, grupo", [("10", "1023", "celetista_publico"), ("10", "2062", "celetista_privado"),
                                                   ("35", "1023", "comissionado")])
def test_cedido_que_nao_e_efetivo_nao_muda_de_grupo(tipo, natureza, grupo):
    assert grupo_e_esfera(tipo, natureza, categoria="410")[0] == grupo


def test_militar_so_em_orgao_publico():
    assert grupo_e_esfera("10", "2062", "21105")[0] == "celetista_privado"


@pytest.mark.parametrize("tipo, grupo", [("31", "servidor"), ("35", "comissionado"), ("95", "temporario_publico"),
                                         ("96", "temporario_publico"), ("97", "temporario_publico")])
def test_cada_vinculo_publico_no_seu_grupo(tipo, grupo):
    assert grupo_e_esfera(tipo, "1023")[0] == grupo


@pytest.mark.parametrize("natureza", ["2011", "2038"])
def test_estatal_nao_e_setor_privado(natureza):
    assert grupo_e_esfera("10", natureza) == ("celetista_publico", "nao_classificado")


@pytest.mark.parametrize("tipo", ["10", "15", "20", "25", "60", "65", "70", "75"])
def test_todos_os_tipos_celetistas(tipo):
    assert grupo_e_esfera(tipo, "2062")[0] == "celetista_privado"


@pytest.mark.parametrize("natureza", ["2062", "3999", "4120", "5010"])
def test_celetista_privado_nao_tem_esfera(natureza):
    assert grupo_e_esfera("10", natureza) == ("celetista_privado", "nao_se_aplica")


@pytest.mark.parametrize("esfera, codigos", [
    ("federal", "1015 1040 1074 1104 1139 1163 1252 1287 1317 1341"),
    ("estadual", "1023 1058 1082 1112 1147 1171 1236 1260 1295 1325"),
    ("municipal", "1031 1066 1120 1155 1180 1244 1279 1309 1333"),
    ("nao_classificado", "1198 1210 1228 1999"),
])
def test_esfera_pela_natureza_juridica(esfera, codigos):
    for natureza in codigos.split():
        assert grupo_e_esfera("10", natureza) == ("celetista_publico", esfera), natureza


@pytest.mark.parametrize("tipo, natureza", [("10", "-1"), ("10", "9999"), ("10", ""), ("30", "2062"), ("55", "2062")])
def test_o_que_nao_se_encaixa_vai_para_outros(tipo, natureza):
    assert grupo_e_esfera(tipo, natureza) == ("outros", "nao_classificado")


def test_salario_zero_ou_vazio_fica_vazio():
    assert aplicar(rem_media="4400.00")["salario"] == 4400
    assert aplicar(rem_media=".00")["salario"] is None
    assert aplicar(rem_media="")["salario"] is None


def test_salario_por_hora():
    assert round(aplicar(rem_media="4400.00", horas="40")["salario_hora"], 2) == 25.38
    assert aplicar(horas="0")["salario_hora"] is None
    assert aplicar(rem_media=".00")["salario_hora"] is None


def test_tempo_de_emprego_com_ponto_decimal():
    assert aplicar(tempo_meses="12.5")["tempo"] == 12.5
    assert aplicar(tempo_meses=".9")["tempo"] == 0.9


def test_escolaridade_traduzida():
    assert aplicar(escolaridade="7")["escolaridade_nome"] == "Médio completo"
    assert aplicar(escolaridade="11")["escolaridade_nome"] == "Doutorado"
    assert aplicar(escolaridade="-1")["escolaridade_nome"] == "ignorada"


@pytest.mark.parametrize("ativo, abandonado, passa_ativo, passa_abandonado", [
    ("1", "0", True, True),    # entra na análise
    ("0", "0", False, True),   # sai e conta só como inativo
    ("1", "1", True, False),   # sai e conta só como abandonado
])
def test_cada_descarte_e_contado_por_um_motivo_so(ativo, abandonado, passa_ativo, passa_abandonado):
    r = aplicar(ativo_3112=ativo, vinculo_abandonado=abandonado)
    assert (r["ativo"], r["nao_abandonado"]) == (passa_ativo, passa_abandonado)


def test_gold_totais_e_medianas():
    con = duckdb.connect()
    con.execute("""
        CREATE TABLE silver AS SELECT *, '330455' AS municipio FROM (VALUES
            (2025, 'servidor', 'Médio completo', 'estadual',  1000.0, 10.0, 12.0),
            (2025, 'servidor', 'Médio completo', 'estadual',  3000.0, 30.0, 24.0),
            (2025, 'servidor', 'Médio completo', 'municipal', NULL,   NULL, 96.0),
            (2025, 'servidor', 'Doutorado',      'municipal', 9000.0, 90.0, 48.0)
        ) AS t(ano, grupo, escolaridade, esfera, salario, salario_hora, tempo_meses)
    """)
    cursor = con.execute(regras.GOLD.format(origem="silver"))
    nomes = [d[0] for d in cursor.description]
    linhas = [dict(zip(nomes, valores)) for valores in cursor.fetchall()]
    gold = {(l["escolaridade"], l["esfera"]): l for l in linhas if l["tempo_casa"] == "todos"}
    novatos = {(l["escolaridade"], l["esfera"]): l for l in linhas if l["tempo_casa"] == "ate_36_meses"}

    # todos: 3 combinações detalhadas, 2 por escolaridade, 2 por esfera e 1 total do grupo
    # ate_36_meses (os dois de 12 e 24 meses): 1 de cada
    assert (len(gold), len(novatos), len(linhas)) == (8, 4, 12)
    assert len({(l["tempo_casa"], l["escolaridade"], l["esfera"]) for l in linhas}) == len(linhas)  # sem duplicados
    assert (novatos[("todas", "todas")]["vinculos"], novatos[("todas", "todas")]["salario"]) == (2, 2000)
    total = gold[("todas", "todas")]
    assert (total["vinculos"], total["com_salario"]) == (4, 3)
    assert total["pct_sem_salario"] == 25.0
    assert total["salario"] == 3000          # mediana de 1000, 3000 e 9000
    assert total["salario_hora"] == 30
    assert total["tempo_meses"] == 36        # o vínculo sem salário conta aqui
    medio = gold[("Médio completo", "todas")]
    assert (medio["vinculos"], medio["com_salario"], medio["salario"]) == (3, 2, 2000)
    assert gold[("todas", "municipal")]["vinculos"] == 2


@pytest.mark.parametrize("vazio", [None, ""])
def test_ativo_vazio_sai_e_conta_so_como_inativo(vazio):
    r = aplicar(ativo_3112=vazio, vinculo_abandonado=vazio)
    assert (r["ativo"], r["nao_abandonado"]) == (False, True)


@pytest.mark.parametrize("vazio", [None, ""])
def test_abandono_vazio_em_ativo_sai_e_conta_como_abandonado(vazio):
    r = aplicar(ativo_3112="1", vinculo_abandonado=vazio)
    assert (r["ativo"], r["nao_abandonado"]) == (True, False)


def test_nao_se_aplica_nao_reprova_a_regra_de_esfera():
    regra = regras.REGRAS_AVISO["esfera_classificada"]
    avaliar = lambda esfera: duckdb.execute(f"SELECT {regra} FROM (SELECT ? AS esfera)", [esfera]).fetchone()[0]
    assert avaliar("nao_se_aplica") is True
    assert avaliar("nao_classificado") is False


def test_valor_vazio_na_silver_nao_se_confunde_com_todas():
    con = duckdb.connect()
    con.execute("""CREATE TABLE silver AS SELECT *, '330455' AS municipio FROM (VALUES
        (2025, 'servidor', NULL, 'estadual', 1000.0, 10.0, 12.0),
        (2025, 'servidor', 'Doutorado', 'estadual', 3000.0, 30.0, 24.0)
    ) AS t(ano, grupo, escolaridade, esfera, salario, salario_hora, tempo_meses)""")
    linhas = con.execute(f"""SELECT escolaridade, vinculos FROM ({regras.GOLD.format(origem="silver")})
        WHERE esfera = 'todas' AND tempo_casa = 'todos' ORDER BY escolaridade NULLS FIRST""").fetchall()
    assert linhas == [(None, 1), ("Doutorado", 1), ("todas", 2)]


@pytest.mark.parametrize("origem, e_amostra", [
    ("/Volumes/c/s/v/amostra", True), ("/Volumes/c/s/v/completo", False),
    ("/Volumes/c/s/v/completo/", False), ("/Volumes/c/s/v/outra", True),  # na dúvida, avisa
])
def test_comentario_da_gold_avisa_quando_nao_e_o_arquivo_completo(origem, e_amostra):
    assert ("AMOSTRA" in regras.comentario_gold(origem)) is e_amostra


def gold_de(linhas_sql):
    con = duckdb.connect()
    con.execute(f"""CREATE TABLE silver AS SELECT *, '330455' AS municipio FROM (VALUES {linhas_sql})
        AS t(ano, grupo, escolaridade, esfera, salario, salario_hora, tempo_meses)""")
    return con.execute(regras.GOLD.format(origem="silver")).to_arrow_table().to_pylist()


def test_gold_ignora_vinculo_de_outra_uf():
    con = duckdb.connect()
    con.execute("""CREATE TABLE silver AS SELECT * FROM (VALUES
        (2025, 'servidor', 'Doutorado', 'estadual', 1000.0, 10.0, 12.0, '330455'),
        (2025, 'servidor', 'Doutorado', 'estadual', 9000.0, 90.0, 12.0, '355030')
    ) AS t(ano, grupo, escolaridade, esfera, salario, salario_hora, tempo_meses, municipio)""")
    linhas = con.execute(regras.GOLD.format(origem="silver")).to_arrow_table().to_pylist()
    assert {(l["vinculos"], l["salario"]) for l in linhas} == {(1, 1000.0)}


def test_ate_36_meses_inclui_o_limite_e_fica_contido_em_todos():
    linhas = gold_de(", ".join(f"(2025, 'servidor', 'Doutorado', 'estadual', 1000.0, 10.0, {t})"
                               for t in ["36.0", "36.1", "NULL"]))
    totais = {l["tempo_casa"]: l["vinculos"] for l in linhas if l["escolaridade"] == l["esfera"] == "todas"}
    assert totais == {"todos": 3, "ate_36_meses": 1}


def test_aviso_de_salario_por_hora_so_em_mestrado_e_doutorado():
    linhas = gold_de(", ".join(f"(2025, 'servidor', '{e}', 'estadual', 1000.0, 10.0, 12.0)"
                               for e in ["Mestrado", "Doutorado", "Médio completo"]))
    com_aviso = {l["escolaridade"] for l in linhas if l["aviso_salario_hora"]}
    assert com_aviso == {"Mestrado", "Doutorado"}


@pytest.mark.parametrize("origem", ["/Volumes/c/s/v/amostra", "/Volumes/c/s/v/completo"])
def test_comentario_da_gold_proibe_somar_os_tempos_de_casa(origem):
    comentario = regras.comentario_gold(origem)
    assert "tempo_casa" in comentario and "nunca somar" in comentario and "por hora" in comentario
