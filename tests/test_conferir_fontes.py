"""Conferência dos arquivos de origem, com arquivos pequenos inventados."""
import hashlib

import pytest

import conferir_fontes


@pytest.fixture
def lista(tmp_path):
    for nome in ("igual.7z", "outro.7z"):
        (tmp_path / "rais").mkdir(exist_ok=True)
        (tmp_path / "rais" / nome).write_bytes(b"conteudo")
    certo = hashlib.sha256(b"conteudo").hexdigest()
    csv = tmp_path / "fontes.csv"
    csv.write_text("arquivo,origem,data_download,bytes,sha256\n"
                   f"rais/igual.7z,ftp://x,2026-12-24,8,{certo}\n"
                   f"rais/outro.7z,ftp://x,2026-12-24,8,{'0' * 64}\n"
                   f"pnad/ausente.zip,ftp://x,2026-12-24,8,{certo}\n", encoding="utf-8")
    return csv


def test_diz_se_bate_mudou_ou_falta(lista):
    assert conferir_fontes.conferir(lista, lista.parent) == [
        ("rais/igual.7z", "bate"), ("rais/outro.7z", "mudou"), ("pnad/ausente.zip", "falta")]


def test_confere_so_a_pasta_pedida(lista):
    assert conferir_fontes.conferir(lista, lista.parent, ["pnad"]) == [("pnad/ausente.zip", "falta")]


def test_pasta_errada_nao_passa_como_conferida(lista):
    with pytest.raises(SystemExit):
        conferir_fontes.conferir(lista, lista.parent, ["pnda"])
