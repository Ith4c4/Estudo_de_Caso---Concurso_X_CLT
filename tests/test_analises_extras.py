"""Faixas de idade e nomes das ocupações."""
import duckdb
import pytest

from analises_extras import FAIXA_IDADE, ler_ocupacoes
from filtrar import RAIZ


def test_faixas_de_idade_nos_limites():
    sql = f"SELECT {FAIXA_IDADE} FROM (SELECT ? AS idade)"
    faixas = [duckdb.execute(sql, [i]).fetchone()[0] for i in (29, 30, 39, 40, 49, 50, None)]
    assert faixas == ["até 29", "30 a 39", "30 a 39", "40 a 49", "40 a 49", "50 ou mais", None]


@pytest.mark.skipif(not (RAIZ / "dados/dicionario/layout.xlsx").exists(),
                    reason="precisa do dicionário oficial: ver Como rodar no README")
def test_nomes_vem_so_da_planilha_de_ocupacao():
    nomes = ler_ocupacoes()
    assert nomes["231105"].startswith("Professor de Nivel Superior")
    assert "230010" not in nomes  # é município, não ocupação
