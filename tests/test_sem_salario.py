"""Mediana reponderada: quem não tem salário é representado pelos parecidos que têm."""
import duckdb

from sem_salario import mediana_reponderada


def test_celula_com_mais_faltantes_pesa_mais():
    con = duckdb.connect()
    con.execute("""CREATE TABLE t AS SELECT * FROM (VALUES
        ('a', 100.0), ('a', 100.0), ('a', 100.0),
        ('b', 500.0), ('b', NULL), ('b', NULL), ('b', NULL), ('b', NULL), ('b', NULL), ('b', NULL), ('b', NULL),
        ('c', NULL)
    ) AS v(celula, salario)""")
    # observada: mediana de 100, 100, 100, 500 = 100; reponderada: 500 vale 8 pessoas contra 3
    mediana, sem_parecido = mediana_reponderada(con, "t", ["celula"])
    assert mediana == 500
    assert sem_parecido == 1  # a célula 'c' não tem ninguém com salário
