"""Filtro do PC e visões locais, com um CSV inventado em memória."""
import io

import duckdb
import pyarrow.parquet as pq
import pytest

import silver_local
from colunas import CODIFICACAO, COLUNAS
from filtrar import filtrar, separar_por_uf

LINHA = {"municipio": "330455", "tipo_vinculo": "30", "natureza": "1023", "cbo": "20310",
         "escolaridade": "9", "rem_media": "4400.00", "horas": "40", "tempo_meses": "12.5",
         "ativo_3112": "1", "idade": "39", "vinculo_abandonado": "0", "categoria": "307",
         "motivo": "00", "mes_admissao": "00", "mes_desligamento": "00", "tipo_admissao": "00",
         "sexo": "1", "raca": "9"}


def arquivo(*linhas, codificacao=CODIFICACAO, sem=()):
    """CSV no formato da RAIS: nomes reais no cabeçalho e uma coluna que não queremos."""
    nomes = [n for n in COLUNAS if n not in sem]
    cabecalho = ",".join(f'"{COLUNAS[n]}"' for n in nomes) + ',"Nacionalidade - Código"'
    corpo = [",".join((LINHA | linha)[n] for n in nomes) + ",1" for linha in linhas]
    return io.BytesIO("\n".join([cabecalho, *corpo, ""]).encode(codificacao))


def test_mantem_so_a_uf_pedida(tmp_path):
    saida = tmp_path / "v.parquet"
    n = filtrar(arquivo({"municipio": "310620"}, {}, {"municipio": "320530"}), saida, ano=2025)
    assert n == 1
    assert pq.read_table(saida)["municipio"].to_pylist() == ["330455"]


def test_grava_so_as_colunas_do_projeto_e_o_ano_como_texto_original(tmp_path):
    saida = tmp_path / "v.parquet"
    filtrar(arquivo({"cbo": "021105", "rem_media": ".00"}), saida, ano=2025)
    tabela = pq.read_table(saida)
    assert tabela.column_names == [*COLUNAS, "ano"]
    linha = tabela.to_pylist()[0]
    assert (linha["cbo"], linha["rem_media"], linha["ano"]) == ("021105", ".00", 2025)


def test_grava_as_colunas_da_fase_b(tmp_path):
    saida = tmp_path / "v.parquet"
    valores = {"motivo": "11", "mes_admissao": "03", "mes_desligamento": "07",
               "tipo_admissao": "02", "sexo": "3", "raca": "8"}
    filtrar(arquivo(valores), saida, ano=2025)
    linha = pq.read_table(saida).to_pylist()[0]
    assert {n: linha.get(n) for n in valores} == valores


def test_limite_para_depois_de_n_linhas(tmp_path):
    saida = tmp_path / "v.parquet"
    assert filtrar(arquivo({}, {}, {}), saida, ano=2025, limite=2) == 2
    assert pq.read_table(saida).num_rows == 2


@pytest.mark.parametrize("origem", [
    arquivo({}, sem=("natureza",)),                  # falta uma coluna
    arquivo({}, codificacao="utf-8"),                # acentos em outra codificação
    arquivo({"municipio": "310620"}),                # nenhuma linha da UF
], ids=["coluna_faltando", "codificacao_errada", "nenhuma_linha"])
def test_falha_sem_deixar_arquivo(tmp_path, origem):
    with pytest.raises((ValueError, KeyError)):
        filtrar(origem, tmp_path / "v.parquet", ano=2025)
    assert list(tmp_path.iterdir()) == []


def test_separa_cada_linha_na_sua_uf_inclusive_99(tmp_path):
    linhas = [{"municipio": m} for m in ["355030", "330455", "999999", "350950"]]
    assert separar_por_uf(arquivo(*linhas), tmp_path, ano=2025, regiao="SP") == {"33": 1, "35": 2, "99": 1}
    assert sorted(p.name for p in tmp_path.iterdir()) == [
        "vinculos_33_SP.parquet", "vinculos_35_SP.parquet", "vinculos_99_SP.parquet"]
    assert pq.read_table(tmp_path / "vinculos_35_SP.parquet")["municipio"].to_pylist() == ["355030", "350950"]


@pytest.mark.parametrize("origem, terminou", [
    (arquivo({}, {"municipio": ""}), lambda: True),   # município sem UF
    (arquivo({}), lambda: False),                     # o 7-Zip acusa erro no fim
    (arquivo(), lambda: True),                        # arquivo sem linha
], ids=["sem_uf", "7zip_com_erro", "vazio"])
def test_separacao_que_falha_nao_deixa_arquivo(tmp_path, origem, terminou):
    with pytest.raises(ValueError):
        separar_por_uf(origem, tmp_path, ano=2025, regiao="SP", terminou=terminou)
    assert list(tmp_path.iterdir()) == []


def test_visoes_classificam_e_separam_os_analisados(tmp_path):
    saida = tmp_path / "v.parquet"
    filtrar(arquivo({}, {"ativo_3112": "0"}, {"vinculo_abandonado": "1"}), saida, ano=2025)
    con = duckdb.connect()
    silver_local.criar_visoes(con, saida.as_posix())
    assert con.execute("SELECT count(*) FROM classificada").fetchone() == (3,)
    assert con.execute("SELECT ano, grupo, esfera, escolaridade, salario, tempo_meses FROM silver").fetchall() == [
        (2025, "militar", "estadual", "Superior completo", 4400.0, 12.5)]
