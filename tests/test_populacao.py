"""População dos municípios, com linhas inventadas no formato da planilha do IBGE."""
import pytest

from populacao import faixa, municipios, numero


@pytest.mark.parametrize("populacao, esperada", [
    (20_000, "até 20 mil"), (20_001, "20 a 100 mil"), (100_000, "20 a 100 mil"),
    (100_001, "100 a 500 mil"), (500_000, "100 a 500 mil"), (500_001, "acima de 500 mil"),
])
def test_limites_das_faixas(populacao, esperada):
    assert faixa(populacao) == esperada


@pytest.mark.parametrize("texto", ["12.345", "12.345(1)", " 12.345 (2) "])
def test_numero_com_nota_de_rodape(texto):
    assert numero(texto) == 12_345


def test_codigo_de_seis_digitos_e_so_linhas_de_municipio():
    linhas = [
        ["ESTIMATIVAS DA POPULAÇÃO", "", "", "", ""],
        ["UF", "COD. UF", "COD. MUNIC", "NOME DO MUNICÍPIO", "POPULAÇÃO ESTIMADA"],
        ["RO", "11", "00015", "Alta Floresta D'Oeste", "22.787"],
        ["DF", "53", "00108", "Brasília", "2.996.899"],
        ["Fonte: IBGE.", "", "", "", ""],
    ]
    assert [(m["municipio"], m["uf"], m["regiao"], m["populacao"], m["faixa"]) for m in municipios(linhas)] == [
        ("110001", "11", "Norte", 22_787, "20 a 100 mil"),
        ("530010", "53", "Centro-Oeste", 2_996_899, "acima de 500 mil"),
    ]
