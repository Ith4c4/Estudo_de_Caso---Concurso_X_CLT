"""Consultas da fase B, com vínculos inventados, no DuckDB."""
import duckdb
import pyarrow as pa
import pytest

import perguntas

MEDIO, SUPERIOR = "Médio completo", "Superior completo"
DIM = [{"municipio": "330001", "faixa": "até 20 mil"}, {"municipio": "330002", "faixa": "acima de 500 mil"},
       {"municipio": "350001", "faixa": "até 20 mil"}, {"municipio": "530010", "faixa": "acima de 500 mil"}]


def vinculos(n=1, **campos):
    padrao = {"ano": 2025, "municipio": "330001", "grupo": "celetista_privado", "esfera": "nao_se_aplica",
              "escolaridade": MEDIO, "salario": 1000.0, "salario_hora": 10.0, "tempo_meses": 12.0, "cbo": "411005", "idade": 35, "horas": 40.0}
    return [padrao | campos] * n


def servidor(n=1, **campos):
    return vinculos(n, **({"grupo": "servidor", "esfera": "municipal"} | campos))


def linhas(con, sql):
    cursor = con.execute(sql)
    nomes = [d[0] for d in cursor.description]
    return [dict(zip(nomes, l)) for l in cursor.fetchall()]


def estrela(silver):
    con = duckdb.connect()
    con.register("silver", pa.Table.from_pylist(silver))
    con.register("dim", pa.Table.from_pylist(DIM))
    con.execute("CREATE TABLE fato AS " + perguntas.FATO_VINCULOS.format(silver="silver", dim="dim"))
    return con


BRONZE = {"municipio": "330001", "grupo": "servidor", "natureza": "1244", "tipo_vinculo": "30", "escolaridade": "7",
          "tempo_meses": "40.0", "ativo_3112": "1", "vinculo_abandonado": "0", "motivo": "00",
          "mes_admissao": "00", "mes_desligamento": "00"}


def desligamentos(*linhas_bronze, con=None):
    con = con or duckdb.connect()
    con.register("classificada", pa.Table.from_pylist([BRONZE | l for l in linhas_bronze]))
    con.execute("CREATE TABLE deslig AS " + perguntas.FATO_DESLIGAMENTOS.format(classificada="classificada"))
    return con


def test_fato_traz_uf_faixa_e_profissao_e_marca_o_que_nao_tem_dimensao():
    con = estrela(servidor(cbo="223505", escolaridade=SUPERIOR) + vinculos(municipio="999999"))
    r = {l["uf"]: l for l in linhas(con, "SELECT * FROM fato")}
    assert (r["33"]["faixa"], r["33"]["profissao"], r["33"]["ate_36"]) == ("até 20 mil", "Enfermeiro", True)
    assert (r["99"]["faixa"], r["99"]["profissao"]) == ("não informado", None)


def test_demitido_entra_nos_desligamentos_e_admitido_no_ano_nao():
    con = desligamentos({"ativo_3112": "0", "motivo": "11", "mes_desligamento": "05"}, {}, {"mes_admissao": "03"})
    r = linhas(con, "SELECT motivo_grupo, sum(vinculos) AS n FROM deslig GROUP BY 1 ORDER BY 1")
    assert [(l["motivo_grupo"], l["n"]) for l in r] == [("nao_saiu", 1), ("sem_justa_causa", 1)]
    chave = linhas(con, "SELECT * FROM deslig WHERE mes_desligamento = 5")[0]
    assert (chave["uf"], chave["esfera"], chave["faixa_tempo_1jan"], chave["abandonado"]) == ("33", "municipal", "ate_36", False)


def test_dimensoes_saem_dos_vinculos():
    con = estrela(servidor(cbo="223505") + vinculos())
    for sql in (perguntas.DIM_OCUPACAO, perguntas.DIM_ESCOLARIDADE, perguntas.DIM_GRUPO):
        assert linhas(con, sql.format(fato="fato"))
    ocupacoes = {l["cbo"]: l["profissao"] for l in linhas(con, perguntas.DIM_OCUPACAO.format(fato="fato"))}
    assert ocupacoes == {"223505": "Enfermeiro", "411005": "não informado"}


def b1(silver, uf="33", escolaridade=MEDIO, tempo="todos"):
    con = estrela(silver)
    r = [l for l in linhas(con, perguntas.B1_ESTADOS.format(fato="fato"))
         if (l["uf"], l["escolaridade"], l["tempo_casa"]) == (uf, escolaridade, tempo)]
    assert len(r) == 1
    return r[0]


@pytest.mark.parametrize("salario, resultado", [(105.0, "empata"), (95.0, "empata"), (105.01, "ganha"), (94.99, "perde")])
def test_b1_empate_inclui_os_limites(salario, resultado):
    r = b1(servidor(100, salario=salario) + vinculos(100, salario=100.0))
    assert (r["resultado"], r["motivo"]) == (resultado, None)
    assert r["salario_privado_ajustado"] == r["salario_privado"]  # mesma distribuição de faixa


def test_b1_mesmo_sinal_com_resultado_diferente_depende():
    # direta +2,9% (empata, o privado é quase todo da cidade grande); ajustada +8% (ganha)
    r = b1(servidor(100, salario=108.0) + vinculos(100, salario=100.0)
           + vinculos(200, municipio="330002", salario=105.0))
    assert (r["resultado_direto"], r["resultado_ajustado"], r["resultado"]) == ("empata", "ganha", "depende")
    assert r["motivo"] == "conta direta e ajustada discordam"
    assert (r["salario_privado"], r["salario_privado_ajustado"], r["cobertura"]) == (105.0, 100.0, 1.0)


def test_b1_faixa_sem_privado_baixa_a_cobertura():
    r = b1(servidor(100, salario=200.0) + servidor(100, municipio="330002", salario=200.0) + vinculos(100))
    assert (r["cobertura"], r["resultado"], r["motivo"]) == (0.5, "depende", "cobertura abaixo de 90%")


def test_b1_poucos_salarios_e_salario_faltando():
    r = b1(servidor(99) + vinculos(100))
    assert (r["poucos_dados"], r["resultado"], r["motivo"]) == (True, "depende", "poucos salários")
    r = b1(servidor(70) + servidor(21, salario=None) + vinculos(100))  # 23% sem salário e menos de 100
    assert (r["marcado_salario"], r["resultado"]) == (True, "salario_faltando")


def test_b1_marca_o_clt_de_prefeitura_e_mostra_a_conta_com_ele():
    r = b1(servidor(100, salario=200.0) + vinculos(100, grupo="celetista_publico", esfera="municipal", salario=50.0)
           + vinculos(100, salario=100.0) + vinculos(1, grupo="celetista_publico", esfera="municipal", salario=50.0))
    assert (r["marcado_clt"], r["resultado"], r["resultado_com_clt"]) == (True, "ganha", "perde")
    assert round(r["peso_clt"], 1) == 50.2 and r["salario_com_clt"] == 50.0


def test_b1_tem_os_26_estados_sem_df_e_os_recortes_de_tempo():
    ufs = ("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53 99").split()
    silver = [l for uf in ufs for l in servidor(municipio=uf + "0001", tempo_meses=40.0)
              + vinculos(municipio=uf + "0001")]
    r = linhas(estrela(silver), perguntas.B1_ESTADOS.format(fato="fato"))
    for tempo in ("todos", "ate_36_meses"):
        estados = [l["uf"] for l in r if l["tempo_casa"] == tempo]
        assert len(estados) == 26 and "53" not in estados and "99" not in estados


def b2(silver, esfera="municipal", medida="mensal"):
    con = estrela(silver)
    return [l for l in linhas(con, perguntas.B2_PROFISSOES.format(fato="fato"))
            if (l["esfera"], l["medida"]) == (esfera, medida)]


def enfermeiros(n, servidores=True, **campos):
    base = {"cbo": "223505", "escolaridade": SUPERIOR} | campos
    return servidor(n, **base) if servidores else vinculos(n, **base)


def test_b2_menos_de_100_nao_aparece_e_100_aparece():
    assert b2(enfermeiros(99) + enfermeiros(100, False)) == []
    [r] = b2(enfermeiros(100, salario=2000.0, salario_hora=30.0) + enfermeiros(100, False, salario=1000.0))
    assert (r["profissao"], r["escolaridade"], r["resultado"], r["diferenca"]) == ("Enfermeiro", SUPERIOR, "ganha", 100.0)
    [h] = b2(enfermeiros(100, salario_hora=30.0) + enfermeiros(100, False), medida="hora")
    assert h["salario_servidor"] == 30.0


def test_b2_so_ate_36_meses_e_escolaridade_da_profissao():
    silver = (enfermeiros(100, tempo_meses=37.0) + enfermeiros(100, escolaridade=MEDIO)
              + enfermeiros(100, False))
    assert b2(silver) == []


def test_b2_total_das_esferas_e_ajuste_por_uf_e_faixa():
    silver = (enfermeiros(100, salario=1080.0) + enfermeiros(100, esfera="estadual", salario=1080.0)
              + enfermeiros(100, False) + enfermeiros(200, False, municipio="350001", salario=1050.0))
    [municipal] = b2(silver)
    assert (municipal["resultado_direto"], municipal["resultado_ajustado"], municipal["resultado"]) == (
        "empata", "ganha", "depende")
    [todas] = b2(silver, esfera="todas")
    assert todas["vinculos_servidor"] == 200


def test_b2_federal_que_muda_sem_o_df_depende():
    silver = (enfermeiros(100, esfera="federal", municipio="530010", salario=3000.0)
              + enfermeiros(100, False, municipio="530010")
              + enfermeiros(100, esfera="federal", salario=1000.0) + enfermeiros(100, False))
    [r] = b2(silver, esfera="federal")
    assert (r["resultado_sem_df"], r["resultado"], r["motivo"]) == ("empata", "depende", "muda sem o DF")
    assert r["diferenca_sem_df"] == 0.0 and r["diferenca"] > 5


PRIVADO = {"grupo": "celetista_privado", "natureza": "2062", "tipo_vinculo": "10"}
DEMITIDO = {"ativo_3112": "0", "motivo": "11", "mes_desligamento": "05"}


def b3(bronze, **filtro):
    con = desligamentos(*bronze)
    alvo = {"tempo_casa": "todos", "grupo": "servidor", "esfera": "municipal", "escolaridade": "todas",
            "contrato": "principal", "variante": "principal"} | filtro
    r = [l for l in linhas(con, perguntas.B3_DESLIGAMENTOS.format(deslig="deslig"))
         if all(l[k] == v for k, v in alvo.items())]
    return {l["grupo_motivo"]: (l["saidas"], l["comecaram"]) for l in r}, r


def test_b3_os_motivos_somam_quem_comecou_o_ano():
    motivos, _ = b3([{}] * 7 + [DEMITIDO] * 2 + [DEMITIDO | {"motivo": "21"}])
    assert motivos == {"nao_saiu": (7, 10), "sem_justa_causa": (2, 10), "pediu": (1, 10)}


def test_b3_abandonado_so_na_variante_com_abandonados():
    bronze = [{}] * 3 + [{"vinculo_abandonado": "1"}]
    assert b3(bronze)[0] == {"nao_saiu": (3, 3)}
    assert b3(bronze, variante="com_abandonados")[0] == {"nao_saiu": (4, 4)}


def test_b3_privado_por_prazo_determinado_fora_do_principal():
    bronze = [PRIVADO] * 3 + [PRIVADO | {"tipo_vinculo": "60"}]
    alvo = {"grupo": "celetista_privado", "esfera": "nao_se_aplica"}
    assert b3(bronze, **alvo)[0] == {"nao_saiu": (3, 3)}
    assert b3(bronze, contrato="com_determinado", **alvo)[0] == {"nao_saiu": (4, 4)}


@pytest.mark.parametrize("demitidos, sobram", [(101, 99), (100, 200)])
def test_b3_pico_precisa_de_mais_de_100_e_mais_de_5_por_cento(demitidos, sobram):
    bronze = [DEMITIDO] * demitidos + [{}] * (200 - demitidos)
    motivos, _ = b3(bronze, variante="sem_picos")
    assert motivos["nao_saiu"][1] == sobram


def test_b3_ordem_que_inverte_entre_recem_chegados():
    antigo, novo = {"tempo_meses": "100.0"}, {"tempo_meses": "20.0"}
    bronze = ([PRIVADO | antigo] * 10 + [PRIVADO | antigo | DEMITIDO] * 10      # privado: 10 de 30 = 33%
              + [PRIVADO | novo] * 10
              + [antigo] * 20                                                  # servidor antigo não sai
              + [novo] * 2 + [novo | DEMITIDO] * 8)                            # servidor novo: 8 de 10
    _, r = b3(bronze)
    assert [l["vale_nos_recem_chegados"] for l in r] == [False] * len(r)
    _, r = b3([PRIVADO | DEMITIDO, PRIVADO, {}, {}])
    assert [l["vale_nos_recem_chegados"] for l in r] == [True]


def test_b3_sem_df():
    bronze = [{"municipio": "530010", "natureza": "1015"}, {"natureza": "1015"}]
    assert b3(bronze, esfera="federal")[0] == {"nao_saiu": (2, 2)}
    assert b3(bronze, esfera="federal", variante="sem_df")[0] == {"nao_saiu": (1, 1)}


def b4(silver, faixa="até 20 mil"):
    con = estrela(silver)
    [r] = [l for l in linhas(con, perguntas.B4_CIDADES.format(fato="fato"))
           if (l["faixa"], l["escolaridade"], l["tempo_casa"]) == (faixa, MEDIO, "todos")]
    return r


def test_b4_parte_da_prefeitura_e_ajuste_por_uf():
    silver = (servidor(100, salario=1080.0) + vinculos(100)
              + vinculos(200, municipio="350001", salario=1050.0)
              + vinculos(100, grupo="comissionado", esfera="municipal", escolaridade=SUPERIOR))
    r = b4(silver)
    assert (r["resultado_direto"], r["resultado_ajustado"], r["resultado"]) == ("empata", "ganha", "depende")
    assert (r["parte_efetivos"], r["parte_comissionados"], r["parte_clt"]) == (20.0, 20.0, 0.0)


def test_b4_deixa_o_df_de_fora():
    silver = servidor(100) + vinculos(100) + vinculos(100, municipio="530010", salario=9000.0)
    con = estrela(silver)
    assert [l["faixa"] for l in linhas(con, perguntas.B4_CIDADES.format(fato="fato")) if l["tempo_casa"] == "todos"] == [
        "até 20 mil"]


def test_b2_diz_quando_o_federal_fica_com_poucos_salarios_sem_o_df():
    silver = (enfermeiros(100, esfera="federal", municipio="530010", salario=3000.0)
              + enfermeiros(100, False, municipio="530010")
              + enfermeiros(50, esfera="federal", salario=3000.0) + enfermeiros(100, False))
    [r] = b2(silver, esfera="federal")
    assert (r["resultado"], r["motivo"]) == ("depende", "poucos salários sem o DF")


def test_b3_federal_que_muda_de_lado_sem_o_df_depende():
    comissionado = {"grupo": "comissionado", "natureza": "1015", "tipo_vinculo": "35"}
    bronze = ([PRIVADO] * 8 + [PRIVADO | DEMITIDO] * 2                                   # privado: 2 em 10
              + [comissionado | DEMITIDO | {"municipio": "530010"}] * 5                  # DF puxa para cima
              + [comissionado | {"municipio": "530010"}] * 5 + [comissionado] * 10)
    con = desligamentos(*bronze)
    con.execute("CREATE TABLE b3 AS " + perguntas.B3_DESLIGAMENTOS.format(deslig="deslig"))
    [r] = [l for l in linhas(con, perguntas.B3_FEDERAL.format(b3="b3"))
           if (l["grupo"], l["tempo_casa"], l["escolaridade"]) == ("comissionado", "todos", "todas")]
    assert (r["com_df"], r["privado_com_df"], r["sem_df"], r["resultado"]) == (25.0, 20.0, 0.0, "depende da comparação")


@pytest.mark.parametrize("idade, faixa", [(18, "até 29"), (29, "até 29"), (30, "30 a 39"), (39, "30 a 39"),
                                          (40, "40 a 49"), (49, "40 a 49"), (50, "50 ou mais")])
def test_faixas_de_idade(idade, faixa):
    assert linhas(estrela(servidor(idade=idade)), "SELECT faixa_idade FROM fato") == [{"faixa_idade": faixa}]


def test_b1_conta_com_idade_nao_muda_a_categoria():
    # o privado mais velho ganha o mesmo que o servidor; o jovem, maioria, ganha a metade
    r = b1(servidor(100, salario=2000.0, idade=55) + vinculos(300, salario=1000.0, idade=25)
           + vinculos(100, salario=2000.0, idade=55))
    assert (r["diferenca"], r["diferenca_ajustada"], r["diferenca_idade"], r["cobertura_idade"]) == (100.0, 100.0, 0.0, 1.0)
    assert r["resultado"] == "ganha"


def test_b1_idade_sem_privado_baixa_so_a_cobertura_da_conta_com_idade():
    r = b1(servidor(100, idade=55) + servidor(100, idade=25) + vinculos(100, idade=25))
    assert (r["cobertura"], r["cobertura_idade"]) == (1.0, 0.5)


def test_b2_marca_privado_com_muito_horista():
    silver = enfermeiros(100) + enfermeiros(70, False) + enfermeiros(30, False, horas=12.0)
    [r] = b2(silver)
    assert (r["horas_servidor"], r["horas_privado"], r["pct_privado_menos_20h"], r["marcado_horista"]) == (
        40.0, 40.0, 30.0, True)
    assert r["diferenca_idade"] == 0.0
    [r] = b2(enfermeiros(100) + enfermeiros(75, False) + enfermeiros(25, False, horas=12.0))
    assert r["marcado_horista"] is False


def test_b0_por_esfera_com_e_sem_o_df():
    novos = {"escolaridade": SUPERIOR}
    silver = (servidor(100, esfera="federal", municipio="530010", salario=3000.0, **novos)
              + vinculos(100, municipio="530010", **novos)
              + servidor(100, esfera="federal", **novos) + vinculos(100, **novos)
              + servidor(50, esfera="estadual", salario=2000.0, **novos)
              + servidor(9, tempo_meses=40.0, **novos))  # não é novo
    r = {l["esfera"]: l for l in linhas(estrela(silver), perguntas.B0_BRASIL.format(fato="fato"))}
    assert set(r) == {"estadual", "federal"}
    assert (r["federal"]["vinculos_servidor"], r["federal"]["vinculos_servidor_sem_df"]) == (200, 100)
    assert (r["federal"]["diferenca_sem_df"], r["federal"]["resultado"]) == (0.0, "depende")
    assert r["estadual"]["diferenca_idade"] == 100.0
