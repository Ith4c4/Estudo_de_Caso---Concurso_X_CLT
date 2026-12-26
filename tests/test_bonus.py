"""Bônus da PNAD Contínua, testado com linhas inventadas."""
import re

import numpy as np
import pytest

import margens
import pnad
from filtrar import RAIZ

PADRAO = {"UF": "33", "VD4002": "1", "V4012": "3", "V4014": "", "V4019": "", "V4028": "", "VD3004": "5",
          "VD4009": "01", "V4039": "040", "VD4016": "00002000", "V1028": "000100.60000000"}
ESTATUTARIO = {"V4012": "4", "V4028": "1", "VD4009": "07", "V4014": "3"}


def pesquisa(pasta, *pessoas):
    """Grava um layout e um arquivo de largura fixa como os do IBGE, com as linhas pedidas."""
    tamanhos = {"UF": 2, "VD4002": 1, "V4012": 1, "V4014": 1, "V4019": 1, "V4028": 1, "VD3004": 1,
                "VD4009": 2, "V4039": 3, "VD4016": 8, "V1028": 15} | {r: 15 for r in pnad.REPLICAS}
    inicio, layout = 1, []
    for nome, n in tamanhos.items():
        layout.append(f"@{inicio:04d} {nome}   {n}.   /* descrição */")
        inicio += n
    (pasta / pnad.LAYOUT).write_text("\n".join(layout), encoding="latin-1")
    linhas = []
    for campos in pessoas:
        p = PADRAO | {r: "000100.00000000" for r in pnad.REPLICAS} | campos
        linhas.append("".join(p[nome].ljust(n) for nome, n in tamanhos.items()))
    (pasta / pnad.DADOS).write_bytes("".join(l + "\r\n" for l in linhas).encode())
    return pasta


def linhas(pasta, *pessoas):
    return pnad.tabela(pnad.ler(pesquisa(pasta, *pessoas))).to_pylist()


def test_le_so_ocupados_e_todos_os_pesos(tmp_path):
    d = pnad.ler(pesquisa(tmp_path, {"V1028200": "000007.50000000"}, {"VD4002": "2"}), replicas=True)
    assert d["V1028"].tolist() == [100.6]
    assert d["replicas"].shape == (1, 200) and d["replicas"][0, [0, 199]].tolist() == [100, 7.5]


def test_linha_de_tamanho_errado_para_a_leitura(tmp_path):
    pasta = pesquisa(tmp_path, {}, {})
    with (pasta / pnad.DADOS).open("ab") as f:
        f.write(b"sobra")
    with pytest.raises(ValueError):
        pnad.ler(pasta)


@pytest.mark.parametrize("campos, esperado", [
    (ESTATUTARIO, "Servidor estatutário"),
    ({"VD4009": "01"}, "CLT privado"),
    ({"VD4009": "02"}, "Sem carteira privado"),
    ({"VD4009": "09", "V4012": "6", "V4019": "1"}, "Conta própria com CNPJ"),
    ({"VD4009": "09", "V4012": "6", "V4019": "2"}, "Conta própria sem CNPJ"),
    ({"VD4009": "07", "V4012": "2"}, "Militar"),
    ({"VD4009": "03", "V4012": "1"}, "Trabalhador doméstico"),
    ({"VD4009": "04", "V4012": "1"}, "Trabalhador doméstico"),
    ({"VD4009": "05", "V4012": "4", "V4028": "2"}, "Público não estatutário"),
    ({"VD4009": "06", "V4012": "4", "V4028": "2"}, "Público não estatutário"),
    ({"VD4009": "08", "V4012": "5"}, "Empregador"),
    ({"VD4009": "10", "V4012": "7"}, "Familiar auxiliar"),
])
def test_cada_posicao_cai_em_uma_categoria(tmp_path, campos, esperado):
    d = pnad.ler(pesquisa(tmp_path, campos))
    assert pnad.categoria(d).tolist() == [esperado]
    assert pnad.tabela(d).num_rows == (esperado in pnad.GRUPOS)


def test_ocupado_sem_categoria_para_tudo(tmp_path):
    with pytest.raises(ValueError):
        pnad.categoria(pnad.ler(pesquisa(tmp_path, {"VD4009": "09", "V4012": "6"})))  # sem resposta sobre CNPJ


def test_linha_completa_da_tabela(tmp_path):
    assert linhas(tmp_path, ESTATUTARIO) == [{
        "grupo": "Servidor estatutário", "escolaridade": "Médio completo", "esfera": "municipal", "uf": "33",
        "renda_mes": 2000, "horas_semana": 40, "renda_hora": 2000 / (40 * 52 / 12), "peso": 101}]


@pytest.mark.parametrize("codigo, nome", [("5", "Médio completo"), ("7", "Superior completo"),
                                          ("6", "Outros"), ("4", "Outros"), ("1", "Outros")])
def test_escolaridade(tmp_path, codigo, nome):
    assert linhas(tmp_path, {"VD3004": codigo})[0]["escolaridade"] == nome


def test_esfera_so_para_servidor(tmp_path):
    assert linhas(tmp_path, {"V4014": "1"})[0]["esfera"] is None


def test_sem_rendimento_fica_vazio_e_nao_zero(tmp_path):
    linha = linhas(tmp_path, {"VD4009": "02", "VD4016": ""})[0]
    assert linha["renda_mes"] is None and linha["renda_hora"] is None and linha["horas_semana"] == 40


def test_mediana_ponderada_uma_por_coluna_de_pesos():
    pesos = np.array([[1, 1], [1, 9], [1, 1]])
    assert margens.medianas(np.array([30, 10, 20]), pesos).tolist() == [20, 10]


def test_margem_usa_a_distancia_ate_a_estimativa():
    assert margens.erro_padrao(10, np.array([9, 11, 12])) == pytest.approx(3 ** 0.5)  # (1 + 1 + 4) / 2


def test_margem_da_diferenca_sai_replica_a_replica():
    a = {"mediana": 10, "replicas": np.array([9, 11, 12])}
    # as réplicas da diferença são 2, 4 e 3: erro 1. Somar os erros de cada lado daria mais
    fora = margens.diferenca(a, {"mediana": 7, "replicas": np.array([7, 7, 9])})
    assert (fora["valor"], fora["margem"], fora["cabe"]) == (3, pytest.approx(1.96), False)
    dentro = margens.diferenca({"mediana": 7, "replicas": np.array([7, 7, 9])},
                               {"mediana": 8, "replicas": np.array([7, 9, 10])})
    assert (dentro["valor"], dentro["margem"], dentro["cabe"]) == (-1, pytest.approx(1.96), True)


@pytest.mark.parametrize("cv, n, esperado", [(15, 100, "confiável"), (15.1, 100, "cautela"), (15, 99, "cautela"),
                                             (30, 50, "cautela"), (30.1, 1000, "não confiável"), (1, 49, "não confiável")])
def test_criterio_de_confianca(cv, n, esperado):
    assert margens.confianca(cv, n) == esperado


def test_sql_do_bonus_passa_pelo_powershell_e_comenta_tudo():
    esquema, tabela = ((RAIZ / f"src/setup/{n}").read_text(encoding="utf-8")
                       for n in ("05_bonus_schema.sql", "06_bonus_tabela.sql"))
    # aspas duplas somem no PowerShell 5.1, e um ; dentro de comentário cortaria o comando
    assert '"' not in esquema + tabela and not re.search(r"'[^'\n]*;[^'\n]*'", esquema + tabela)
    assert re.findall(r"^  (\w+) \w+ COMMENT '", tabela, re.M) == pnad.COLUNAS
    assert re.search(r"^\) COMMENT '", tabela, re.M)
    assert set(re.findall(r"rais_concurso\.(\w+)", esquema + tabela)) == {"bonus_pnad"}
