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
              "escolaridade": MEDIO, "salario": 1000.0, "salario_hora": 10.0, "tempo_meses": 12.0, "cbo": "411005"}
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
