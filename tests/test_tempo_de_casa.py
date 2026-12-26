"""Faixas de tempo de casa e quem entra na conta."""
import duckdb

from tempo_de_casa import FAIXA_TEMPO, medir


def test_faixas_de_tempo_nos_limites():
    sql = f"SELECT {FAIXA_TEMPO} FROM (SELECT CAST(? AS DOUBLE) AS tempo_meses)"
    faixas = [duckdb.execute(sql, [m]).fetchone()[0]
              for m in (0, 36, 36.5, 37, 60, 61, 120, 121, 240, 240.5, None)]
    assert faixas == ["até 36", "até 36", "37 a 60", "37 a 60", "37 a 60", "61 a 120", "61 a 120",
                      "121 a 240", "121 a 240", "mais de 240", None]


def test_so_entram_superior_completo_privado_e_servidor_das_tres_esferas():
    con = duckdb.connect()
    con.execute("""CREATE TABLE silver AS SELECT * FROM (VALUES
        ('330455', 'servidor', 'municipal', 'Superior completo', 1000.0, 10.0),
        ('350000', 'servidor', 'municipal', 'Superior completo', 3000.0, 10.0),
        ('350000', 'servidor', 'municipal', 'Superior completo', NULL, 10.0),
        ('350000', 'celetista_privado', 'não classificado', 'Superior completo', 500.0, 50.0),
        ('350000', 'celetista_publico', 'municipal', 'Superior completo', 9.0, 10.0),
        ('350000', 'servidor', 'municipal', 'Mestrado', 9.0, 10.0)
    ) AS t(municipio, grupo, esfera, escolaridade, salario, tempo_meses)""")
    assert medir(con) == {
        ("Brasil", "municipal", "até 36"): (3, 2, 2000.0),
        ("RJ", "municipal", "até 36"): (1, 1, 1000.0),
        ("Brasil", "privado", "37 a 60"): (1, 1, 500.0),
    }
