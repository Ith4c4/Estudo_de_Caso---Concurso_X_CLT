"""O CLI devolve nulo como texto vazio; o resto continua sendo diferença."""
import subprocess
from pathlib import Path

import pytest

import conferir
from conferir import arquivos_brasil, igual
from conferir_b import comparar_tabela


def test_nulo_do_cli_e_igual_a_nulo_do_pc():
    assert igual(None, "")
    assert igual(None, None)


def test_numero_contra_vazio_e_divergencia():
    assert not igual(0.0, "")
    assert not igual(None, "0")


def test_texto_se_compara_como_texto():
    assert igual("aviso", "aviso")
    assert not igual("aviso", "outro")


def test_booleano_do_cli_vem_como_texto():
    assert igual(True, "true") and igual(False, "false")
    assert not igual(True, "false")
    assert not igual(False, "")


def test_diferenca_quase_zero_nao_e_divergencia():
    assert igual(0.0, "1e-14")
    assert not igual(0.0, "0.001")


def test_so_os_arquivos_das_ufs_carregadas(tmp_path):
    for nome in ["vinculos_33_MG_ES_RJ", "vinculos_33_NI", "vinculos_35_SP"]:
        (tmp_path / f"{nome}.parquet").touch()
    achados = [Path(a).name for a in arquivos_brasil(["33"], tmp_path)]
    assert achados == ["vinculos_33_MG_ES_RJ.parquet", "vinculos_33_NI.parquet"]


def test_uf_sem_arquivo_para_tudo(tmp_path):
    with pytest.raises(SystemExit):
        arquivos_brasil(["33"], tmp_path)


def test_tabela_igual_em_outra_ordem():
    pc = [("RJ", 1.5, True), ("ES", None, False)]
    nuvem = [["ES", "", "false"], ["RJ", "1.5", "true"]]
    assert comparar_tabela("t", ["uf"], ["uf", "valor", "marca"], pc, nuvem) == []


def test_tabela_aponta_coluna_diferente_e_linha_que_falta():
    ruins = comparar_tabela("t", ["uf"], ["uf", "valor"], [("RJ", 1.5), ("ES", 2.0)], [["RJ", "1.6"]])
    assert len(ruins) == 2 and "ES" in ruins[0] and "valor" in ruins[1]


def test_chave_repetida_e_divergencia():
    assert comparar_tabela("t", ["uf"], ["uf"], [("RJ",), ("RJ",)], [["RJ"]])


def test_consulta_que_falha_mostra_o_erro_do_databricks(monkeypatch):
    monkeypatch.setattr(conferir.subprocess, "run", lambda *a, **k: subprocess.CompletedProcess(
        a, 1, stdout="", stderr="TABLE_OR_VIEW_NOT_FOUND: gold.x"))
    with pytest.raises(SystemExit, match="TABLE_OR_VIEW_NOT_FOUND"):
        conferir.no_databricks("SELECT 1")
