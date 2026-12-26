"""O arquivo de comentários cobre as 14 tabelas e passa inteiro pelo PowerShell e pelo CLI."""
import re

from filtrar import COLUNAS, RAIZ

LINHAS = [l for l in (RAIZ / "src/setup/03_comentarios.sql").read_text(encoding="utf-8").splitlines()
          if l.startswith("ALTER")]
# o texto não pode ter ; (o README separa os comandos por ele) nem aspas (o PowerShell 5.1 as estraga)
FORMATO = re.compile(r"ALTER MATERIALIZED VIEW rais_concurso\.(bronze|silver|gold)\.(\w+) "
                     r"ALTER COLUMN (\w+) COMMENT '[^';\"\\]+';")


def test_um_comentario_por_coluna_das_14_tabelas():
    achados = [FORMATO.fullmatch(l) for l in LINHAS]
    assert all(achados)
    colunas = [m.groups() for m in achados]
    assert len(colunas) == len(set(colunas)) == 189
    assert len({c[:2] for c in colunas}) == 14
    assert {c for s, t, c in colunas if s == "bronze"} == set(COLUNAS) | {"ano"}


def test_auditoria_olha_as_tres_camadas():
    sql = (RAIZ / "src/setup/04_auditoria.sql").read_text(encoding="utf-8")
    assert "'bronze', 'silver', 'gold'" in sql and "MATERIALIZED_VIEW" in sql
