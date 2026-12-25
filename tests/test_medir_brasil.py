"""Critério de 'foge do RJ' e contagem do tempo de casa incoerente, com linhas inventadas."""
import duckdb
import pytest

from medir_brasil import TEMPO_1JAN, foge


@pytest.mark.parametrize("valor, base, rj, esperado", [
    (21.0, 5000, 10.0, True), (20.0, 5000, 10.0, False),  # mais de 10 pontos
    (0.0, 5000, 11.0, True),                              # para baixo também conta
    (90.0, 999, 10.0, False),                             # recorte pequeno não marca
    (None, 0, 10.0, False),
])
def test_foge_do_rj(valor, base, rj, esperado):
    assert foge(valor, base, rj, pontos=10) is esperado


def test_classifica_o_tempo_de_casa_em_1_de_janeiro():
    con = duckdb.connect()
    con.execute("""CREATE TABLE t AS SELECT * FROM (VALUES
        ('saiu_ok', '40.0', '0', '06'), ('ficou_ok', '48.0', '1', '00'),
        ('menos_um', '11.0', '1', '00'), ('alem', '10.9', '1', '00'), ('vazio', '', '1', '00')
    ) AS t(caso, tempo_meses, ativo_3112, mes_desligamento)""")
    assert dict(con.execute(f"""SELECT caso, CASE WHEN m IS NULL THEN 'sem' WHEN m < -1 THEN 'alem' ELSE 'vale' END
        FROM (SELECT caso, {TEMPO_1JAN} AS m FROM t)""").fetchall()) == {
        "saiu_ok": "vale", "ficou_ok": "vale", "menos_um": "vale", "alem": "alem", "vazio": "sem"}
