"""Amostra: no máximo N linhas por grupo, esfera e motivo, sem colunas novas."""
import duckdb

from amostra import amostrar


def test_limite_por_grupo_esfera_e_motivo(tmp_path):
    con = duckdb.connect()
    # 5 analisados, 3 inativos e 2 abandonados de servidor estadual; 1 analisado municipal
    con.execute("""CREATE TABLE classificada AS
        SELECT i AS id, 'servidor' AS grupo, '1023' AS natureza,
               CASE WHEN i BETWEEN 5 AND 7 THEN '0' ELSE '1' END AS ativo_3112,
               CASE WHEN i >= 8 THEN '1' ELSE '0' END AS vinculo_abandonado
        FROM range(10) t(i)
        UNION ALL SELECT 10, 'servidor', '1244', '1', '0'""")
    destino = tmp_path / "ano=2025" / "vinculos.parquet"

    resumo = amostrar(con, destino, {"analisado": 3, "inativo": 2, "abandonado": 1})

    assert resumo == [("servidor", "estadual", "abandonado", 1), ("servidor", "estadual", "analisado", 3),
                      ("servidor", "estadual", "inativo", 2), ("servidor", "municipal", "analisado", 1)]
    colunas = [d[0] for d in con.execute(f"SELECT * FROM read_parquet('{destino.as_posix()}', hive_partitioning = false)").description]
    assert colunas == ["id", "natureza", "ativo_3112", "vinculo_abandonado"]  # sem a coluna grupo
