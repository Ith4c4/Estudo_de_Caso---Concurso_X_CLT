"""Regras da fase B, com linhas inventadas."""
import duckdb
import pytest

import regras


def responder(expressao, **campos):
    colunas = ", ".join(f"? AS {nome}" for nome in campos)
    return duckdb.execute(f"SELECT {expressao} FROM (SELECT {colunas})", list(campos.values())).fetchone()[0]


MOTIVOS = {
    "nao_saiu": [0], "sem_justa_causa": [11], "justa_causa": [10], "pediu": [20, 21], "acordo": [90],
    "fim_contrato": [12], "empresa_encerrou": [24], "morte_empregador": [65],
    "nao_e_perda": [22, 30, 31, 32, 33, 34, 35, 36, 40],
    "aposentadoria_ou_morte": [50, 60, 62, 63, 64, 70, 71, 72, 73, 74, 75, 76, 78, 79, 80, 81, 82],
    "desconhecido": [13, 99],
}


@pytest.mark.parametrize("grupo, codigo", [(g, c) for g, codigos in MOTIVOS.items() for c in codigos])
def test_cada_motivo_no_seu_grupo(grupo, codigo):
    assert responder(regras.MOTIVO_GRUPO, motivo=f"{codigo:02d}") == grupo


@pytest.mark.parametrize("mes, comecou", [("00", True), ("0", True), ("06", False), ("", False)])
def test_comecou_o_ano_empregado(mes, comecou):
    assert bool(responder(regras.COMECOU_ANO, mes_admissao=mes)) is comecou


@pytest.mark.parametrize("tipo, entra", [("10", True), ("25", True), ("30", True), ("31", True), ("35", True),
                                         ("60", False), ("65", False), ("70", False), ("75", False)])
def test_prazo_indeterminado_tira_so_o_clt_determinado(tipo, entra):
    assert responder(regras.PRAZO_INDETERMINADO, tipo_vinculo=tipo) is entra


@pytest.mark.parametrize("cbo, profissao", [
    ("231205", "Professor da educação básica"), ("331105", "Professor da educação básica"), ("331110", None),
    ("234205", "Professor universitário"), ("223505", "Enfermeiro"), ("322205", "Técnico de enfermagem"),
    ("322230", None), ("225125", "Médico"), ("251605", "Assistente social"), ("251610", None),
    ("241005", "Advogado"), ("241205", None), ("411010", "Assistente administrativo"), ("411005", None),
    ("782305", "Motorista"), ("-1", None), ("2235", None),
])
def test_profissao_pela_cbo(cbo, profissao):
    assert responder(regras.PROFISSAO, cbo=cbo) == profissao


@pytest.mark.parametrize("profissao, escolaridade, entra", [
    ("Médico", "Superior completo", True), ("Médico", "Mestrado", False),
    ("Professor universitário", "Doutorado", True), ("Professor universitário", "Médio completo", False),
    ("Motorista", "Médio completo", True), ("Motorista", "Superior completo", False),
])
def test_escolaridade_de_cada_profissao(profissao, escolaridade, entra):
    assert bool(responder(regras.ESCOLARIDADE_DA_PROFISSAO, profissao=profissao, escolaridade=escolaridade)) is entra


@pytest.mark.parametrize("tempo, ativo, mes, faixa", [
    ("40.0", "0", "06", "ate_36"),          # saiu em junho: 34
    ("48.0", "1", "00", "ate_36"),          # ficou: 36
    ("49.0", "1", "00", "mais_de_36"),
    ("11.0", "1", "00", "ate_36"),          # -1 vira 0
    ("10.9", "1", "00", "nao_informado"),   # -1,1
    ("", "1", "00", "nao_informado"),
])
def test_tempo_de_casa_em_1_de_janeiro(tempo, ativo, mes, faixa):
    assert responder(regras.FAIXA_TEMPO_1JAN, tempo_meses=tempo, ativo_3112=ativo, mes_desligamento=mes) == faixa


def test_comentario_da_gold_aceita_a_pasta_do_brasil():
    assert "AMOSTRA" not in regras.comentario_gold("/Volumes/c/s/v/brasil/")
