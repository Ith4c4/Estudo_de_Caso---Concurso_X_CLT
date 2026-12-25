"""Marcas de cautela e formato dos números."""
from resultados import br, marcas


def test_marcas_nos_limites():
    assert marcas((100, 20.0)) == ""
    assert marcas((99, 20.1)) == "poucos dados; muito salário faltando"


def test_diferenca_herda_as_marcas_dos_dois_lados():
    assert marcas((5000, 25.0), (50, 1.0)) == "poucos dados; muito salário faltando"


def test_numero_em_formato_brasileiro():
    assert br(1234567.891, 2) == "1.234.567,89"
    assert br(None) == "-"
    assert br(-3.04, 1, sinal=True) == "-3,0"
    assert br(3, 1, sinal=True) == "+3,0"
