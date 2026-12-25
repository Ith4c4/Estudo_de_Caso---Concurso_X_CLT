"""Conferência do total por UF, com linhas inventadas."""
import duckdb
import pytest

from conferir_uf import CONTAGEM, ESPERADO, divergencias


def test_total_esperado_soma_o_do_sumario():
    assert len(ESPERADO) == 28  # 27 UFs e o NI
    assert sum(ESPERADO.values()) == 59_970_945


def test_contagem_igual_nao_diverge():
    assert divergencias(dict(ESPERADO)) == []


@pytest.mark.parametrize("mudanca, uf", [
    ({"33": 4_871_281}, "33"),  # um a menos
    ({"99": None}, "99"),       # NI ausente
    ({"34": 1}, "34"),          # UF que não existe
], ids=["um_a_menos", "ausente", "a_mais"])
def test_qualquer_diferenca_aparece(mudanca, uf):
    contagens = {k: v for k, v in (ESPERADO | mudanca).items() if v is not None}
    [linha] = divergencias(contagens)
    assert linha.startswith(uf + ":")


def test_conta_so_ativos_nao_abandonados_por_uf():
    con = duckdb.connect()
    con.execute("""CREATE TABLE t AS SELECT * FROM (VALUES
        ('330455', '1', '0'), ('330100', '1', '0'), ('355030', '1', '0'), ('999999', '1', '0'),
        ('330455', '0', '0'), ('330455', '1', '1')
    ) AS t(municipio, ativo_3112, vinculo_abandonado)""")
    assert dict(con.execute(CONTAGEM.format(tabela="t")).fetchall()) == {"33": 2, "35": 1, "99": 1}
