"""O CLI devolve nulo como texto vazio; o resto continua sendo diferença."""
from conferir import igual


def test_nulo_do_cli_e_igual_a_nulo_do_pc():
    assert igual(None, "")
    assert igual(None, None)


def test_numero_contra_vazio_e_divergencia():
    assert not igual(0.0, "")
    assert not igual(None, "0")


def test_texto_se_compara_como_texto():
    assert igual("aviso", "aviso")
    assert not igual("aviso", "outro")
