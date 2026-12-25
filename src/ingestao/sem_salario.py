"""Tarefa 6: quem está sem salário, e o quanto isso pode mudar as medianas."""
import sys

import duckdb

import silver_local
from conferencia import tabela
from filtrar import RAIZ

LIMITE_EFETIVOS = 20.0  # % sem salário que manda parar, em qualquer esfera
CELULAS = ["esfera", "natureza", "escolaridade", "faixa_idade", "faixa_tempo"]
PCT_SEM = "round(100.0 * count(*) FILTER (WHERE salario IS NULL) / count(*), 1)"


def mediana_reponderada(con, origem: str, celulas: list[str]) -> tuple[float, int]:
    """Cada vínculo com salário representa (total da célula / com salário na célula) vínculos.

    Devolve a mediana e quantos vínculos estão em células sem ninguém com salário.
    Supõe que, dentro da célula, a falta não depende do salário.
    """
    colunas = ", ".join(celulas)
    con.execute(f"""CREATE OR REPLACE TEMP TABLE pesos AS
        SELECT {colunas}, count(*) AS total, count(salario) AS com FROM {origem} GROUP BY ALL""")
    mediana = con.execute(f"""
        WITH v AS (
            SELECT salario, sum(total / com) AS peso
            FROM {origem} JOIN pesos USING ({colunas})
            WHERE salario IS NOT NULL GROUP BY salario),
        acumulado AS (
            SELECT salario, sum(peso) OVER (ORDER BY salario) AS ate, sum(peso) OVER () AS total FROM v)
        SELECT min(salario) FROM acumulado WHERE ate >= total / 2 - 1e-6""").fetchone()[0]
    sem_parecido = con.execute("SELECT coalesce(sum(total), 0) FROM pesos WHERE com = 0").fetchone()[0]
    return mediana, sem_parecido


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/completo/ano=2025/vinculos.parquet").as_posix())
    con.execute("""CREATE TEMP TABLE base AS
        SELECT CASE WHEN grupo = 'servidor_cedido' THEN 'servidor' ELSE grupo END AS grupo, esfera, natureza, municipio, escolaridade, categoria, salario, salario_hora, horas,
               tempo_meses, try_cast(idade AS INT) AS idade,
               CASE WHEN try_cast(idade AS INT) < 30 THEN '1. até 29' WHEN try_cast(idade AS INT) < 40 THEN '2. 30 a 39'
                    WHEN try_cast(idade AS INT) < 50 THEN '3. 40 a 49' WHEN try_cast(idade AS INT) < 60 THEN '4. 50 a 59'
                    ELSE '5. 60 ou mais' END AS faixa_idade,
               CASE WHEN tempo_meses < 12 THEN '1. menos de 1 ano' WHEN tempo_meses < 60 THEN '2. 1 a 5 anos'
                    WHEN tempo_meses < 120 THEN '3. 5 a 10 anos' WHEN tempo_meses < 240 THEN '4. 10 a 20 anos'
                    ELSE '5. 20 anos ou mais' END AS faixa_tempo
        FROM silver WHERE grupo IN ('servidor', 'servidor_cedido', 'celetista_privado')""")

    tabela(con, "1a. Sem salário por grupo e esfera",
           f"SELECT grupo, esfera, count(*) AS vinculos, {PCT_SEM} AS pct_sem FROM base GROUP BY ROLLUP (grupo, esfera) ORDER BY 1, 2")
    acima = con.execute(f"""SELECT esfera, {PCT_SEM} FROM base WHERE grupo = 'servidor'
        GROUP BY 1 HAVING {PCT_SEM} > {LIMITE_EFETIVOS}""").fetchall()
    print(f"\nesferas de efetivos acima de {LIMITE_EFETIVOS}%: {acima or 'nenhuma'}")
    tabela(con, "1b. Por natureza jurídica (1000 vínculos ou mais)", f"""
        SELECT grupo, esfera, natureza, count(*) AS vinculos, {PCT_SEM} AS pct_sem,
               round(100.0 * count(*) FILTER (WHERE salario IS NULL)
                     / sum(count(*) FILTER (WHERE salario IS NULL)) OVER (PARTITION BY grupo), 1) AS pct_dos_faltantes_do_grupo
        FROM base GROUP BY 1, 2, 3 HAVING count(*) >= 1000 ORDER BY grupo DESC, vinculos DESC""")
    # natureza + município é o mais perto que a base chega de "um órgão"
    tabela(con, "1c. Servidores: onde estão os faltantes (natureza x município)", f"""
        SELECT natureza, municipio, count(*) AS vinculos, {PCT_SEM} AS pct_sem,
               round(100.0 * count(*) FILTER (WHERE salario IS NULL)
                     / sum(count(*) FILTER (WHERE salario IS NULL)) OVER (), 1) AS pct_dos_faltantes
        FROM base WHERE grupo = 'servidor' GROUP BY 1, 2
        ORDER BY count(*) FILTER (WHERE salario IS NULL) DESC LIMIT 10""")

    tabela(con, "2a. Com e sem salário", """
        SELECT grupo, CASE WHEN salario IS NULL THEN 'sem' ELSE 'com' END AS salario_informado, count(*) AS vinculos,
               median(idade) AS idade_mediana, median(tempo_meses) AS tempo_mediano_meses,
               round(100.0 * count(*) FILTER (WHERE escolaridade = 'Superior completo'
                     OR escolaridade IN ('Mestrado', 'Doutorado')) / count(*), 1) AS pct_superior,
               round(100.0 * count(*) FILTER (WHERE escolaridade = 'Médio completo') / count(*), 1) AS pct_medio
        FROM base GROUP BY 1, 2 ORDER BY 1, 2""")
    for titulo, coluna in [("escolaridade", "escolaridade"), ("idade", "faixa_idade"), ("tempo de emprego", "faixa_tempo")]:
        tabela(con, f"2b. Sem salário por {titulo}", f"""
            SELECT grupo, {coluna}, count(*) AS vinculos, {PCT_SEM} AS pct_sem, round(median(salario), 2) AS salario_mediano
            FROM base GROUP BY 1, 2 ORDER BY 1, 2""")

    print("\n## 2c. Mediana observada x reponderada\ngrupo | esfera | observada | reponderada | sem parecido")
    for grupo, esfera in con.execute("""SELECT DISTINCT grupo, unnest([esfera, 'todas']) FROM base ORDER BY 1, 2""").fetchall():
        filtro = f"grupo = '{grupo}'" + ("" if esfera == "todas" else f" AND esfera = '{esfera}'")
        con.execute(f"CREATE OR REPLACE TEMP VIEW recorte AS SELECT * FROM base WHERE {filtro}")
        observada = con.execute("SELECT median(salario) FROM recorte").fetchone()[0]
        reponderada, sem_parecido = mediana_reponderada(con, "recorte", CELULAS)
        print(f"{grupo} | {esfera} | {observada:.2f} | {reponderada:.2f} | {sem_parecido}")

    tabela(con, "3. Por categoria do trabalhador", f"""
        SELECT grupo, categoria, count(*) AS vinculos, {PCT_SEM} AS pct_sem, median(horas) AS horas_medianas,
               round(median(salario), 2) AS salario_mediano, round(median(salario_hora), 2) AS hora_mediana
        FROM base GROUP BY 1, 2 HAVING count(*) >= 500 OR categoria = '410' ORDER BY 1, vinculos DESC""")

    tabela(con, "4a. Horas contratadas", f"""
        SELECT grupo, CASE WHEN coalesce(horas, 0) <= 0 THEN '0. zero ou vazio' WHEN horas < 10 THEN '1. menos de 10'
                           WHEN horas < 20 THEN '2. 10 a 19' WHEN horas < 30 THEN '3. 20 a 29'
                           WHEN horas < 40 THEN '4. 30 a 39' WHEN horas <= 44 THEN '5. 40 a 44'
                           ELSE '6. mais de 44' END AS faixa, count(*) AS vinculos, {PCT_SEM} AS pct_sem,
               round(median(salario), 2) AS salario_mediano, round(median(salario_hora), 2) AS hora_mediana
        FROM base GROUP BY 1, 2 ORDER BY 1, 2""")
    tabela(con, "4b. Mediana por hora com e sem os contratos de menos de 10 horas", """
        SELECT grupo, unnest_esfera AS esfera,
               count(*) FILTER (WHERE horas < 10) AS menos_de_10,
               round(100.0 * count(*) FILTER (WHERE horas < 10) / count(*), 2) AS pct,
               round(median(salario_hora), 2) AS hora_com_todos,
               round(median(salario_hora) FILTER (WHERE horas >= 10), 2) AS hora_sem_eles,
               round(median(salario), 2) AS mensal_com_todos,
               round(median(salario) FILTER (WHERE horas >= 10), 2) AS mensal_sem_eles
        FROM (SELECT *, unnest([esfera, 'todas']) AS unnest_esfera FROM base)
        GROUP BY 1, 2 ORDER BY 1, 2""")

    print("\n## 5. Sensibilidade\nrecorte | vinculos | salario_mediano | hora_mediana | tempo_mediano_meses")
    for nome, filtro in [
        ("servidor, todos", "grupo = 'servidor'"),
        ("servidor, sem os cedidos (410)", "grupo = 'servidor' AND categoria <> '410'"),
        ("servidor, só com salário", "grupo = 'servidor' AND salario IS NOT NULL"),
        ("privado, todos", "grupo = 'celetista_privado'"),
        ("privado, sem os intermitentes (111)", "grupo = 'celetista_privado' AND categoria <> '111'"),
        ("privado, só com salário", "grupo = 'celetista_privado' AND salario IS NOT NULL"),
    ]:
        v = con.execute(f"""SELECT count(*), round(median(salario), 2), round(median(salario_hora), 2),
            median(tempo_meses) FROM base WHERE {filtro}""").fetchone()
        print(" | ".join(map(str, (nome, *v))))
    tabela(con, "5b. Servidores: cedidos x menos de 10 horas", """
        SELECT categoria = '410' AS cedido, coalesce(horas < 10, false) AS menos_de_10, count(*) AS vinculos
        FROM base WHERE grupo = 'servidor' GROUP BY 1, 2 ORDER BY 1, 2""")

    tabela(con, "6. Depois da decisão: servidor sem os cedidos", f"""
        SELECT coalesce(esfera, 'todas') AS esfera, count(*) AS vinculos, {PCT_SEM} AS pct_sem,
               round(median(salario), 2) AS salario_mediano, round(median(salario_hora), 2) AS hora_mediana,
               median(tempo_meses) AS tempo_mediano_meses
        FROM (SELECT esfera, salario, salario_hora, tempo_meses FROM silver WHERE grupo = 'servidor')
        GROUP BY ROLLUP (esfera) ORDER BY 1""")
    tabela(con, "7. Cedidos (410) por grupo",
           "SELECT grupo, count(*) AS vinculos FROM silver WHERE categoria = '410' GROUP BY 1 ORDER BY 2 DESC")


if __name__ == "__main__":
    main()
