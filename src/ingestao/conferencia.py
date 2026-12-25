"""Tarefa 5: contagem oficial e conferência dos militares (CBO grupo 0 x categorias 307 e 314)."""
import sys

import duckdb

import silver_local
import regras
from filtrar import RAIZ

OFICIAL_RJ_2025 = 4_871_282  # Tabela 2 oficial da RAIS 2025
MILITARES = "('militar', 'militar_nao_confirmado')"
LIMITE_DIVERGENCIA = 1.0     # % dos vínculos apontados por pelo menos uma das duas fontes


def tabela(con, titulo: str, sql: str) -> None:
    print(f"\n## {titulo}")
    cursor = con.execute(sql)
    print(" | ".join(d[0] for d in cursor.description))
    for linha in cursor.fetchall():
        print(" | ".join("-" if v is None else str(v) for v in linha))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/completo/ano=2025/vinculos.parquet").as_posix())

    tabela(con, "Descartes", f"""
        SELECT count(*) AS linhas_rj,
               count(*) FILTER (WHERE NOT ({regras.ATIVO})) AS inativos,
               count(*) FILTER (WHERE NOT ({regras.NAO_ABANDONADO})) AS ativos_abandonados,
               count(*) FILTER (WHERE ({regras.ATIVO}) AND ({regras.NAO_ABANDONADO})) AS analisados
        FROM classificada""")
    total = con.execute("SELECT count(*) FROM silver").fetchone()[0]
    print(f"\nanalisados {total} | oficial {OFICIAL_RJ_2025} | diferença {total - OFICIAL_RJ_2025}")

    con.execute(f"""
        CREATE VIEW cruzado AS
        SELECT *, coalesce({regras.CBO_MILITAR}, false) AS pela_cbo,
               categoria IN ('307', '314') AS pela_categoria
        FROM silver""")
    ambos, so_cbo, so_cat, cbo_privado = con.execute(f"""
        SELECT count(*) FILTER (WHERE grupo IN {MILITARES} AND pela_categoria),
               count(*) FILTER (WHERE grupo IN {MILITARES} AND NOT pela_categoria),
               count(*) FILTER (WHERE grupo NOT IN {MILITARES} AND pela_categoria),
               count(*) FILTER (WHERE grupo NOT IN {MILITARES} AND pela_cbo)
        FROM cruzado""").fetchone()
    divergencia = 100 * (so_cbo + so_cat) / (ambos + so_cbo + so_cat)
    print(f"\n## Militares\nas duas fontes {ambos} | só CBO {so_cbo} | só categoria {so_cat} "
          f"| CBO 0 fora de órgão público (não contados) {cbo_privado}")
    print(f"divergência {divergencia:.2f}% (limite {LIMITE_DIVERGENCIA}%)")

    con.execute("""
        CREATE VIEW recorte AS
        SELECT *, CASE WHEN grupo = 'militar' THEN 'militar, duas fontes'
                       WHEN grupo = 'militar_nao_confirmado' THEN 'militar, só CBO'
                       WHEN grupo IN ('servidor', 'servidor_cedido') THEN 'servidor' END AS recorte,
               CASE substr(lpad(trim(cbo), 6, '0'), 1, 2) WHEN '01' THEN 'Forças Armadas'
                    WHEN '02' THEN 'PM' WHEN '03' THEN 'Bombeiro' END AS forca
        FROM cruzado""")
    medidas = """count(*) AS vinculos,
        round(100.0 * count(*) FILTER (WHERE salario IS NULL) / count(*), 1) AS pct_sem_salario,
        median(try_cast(idade AS INT)) AS idade_mediana,
        round(median(salario), 2) AS salario_mediano,
        median(tempo_meses) AS tempo_mediano_meses"""
    tabela(con, "Comparação", f"SELECT recorte, {medidas} FROM recorte WHERE recorte IS NOT NULL GROUP BY 1 ORDER BY 1")
    so = "FROM recorte WHERE recorte = 'militar, só CBO'"
    tabela(con, "Só CBO: esfera e natureza", f"SELECT esfera, natureza, {medidas} {so} GROUP BY 1, 2 ORDER BY vinculos DESC")
    tabela(con, "Só CBO: força", f"SELECT forca, {medidas} {so} GROUP BY 1 ORDER BY vinculos DESC")
    tabela(con, "Só CBO: categoria", f"SELECT categoria, {medidas} {so} GROUP BY 1 ORDER BY vinculos DESC")
    tabela(con, "Só CBO: tipo de vínculo", f"SELECT tipo_vinculo, count(*) AS vinculos {so} GROUP BY 1 ORDER BY 2 DESC")
    tabela(con, "Força x categoria (todos os militares)", """
        SELECT forca, categoria, count(*) AS vinculos,
               round(100.0 * count(*) FILTER (WHERE salario IS NULL) / count(*), 1) AS pct_sem_salario
        FROM recorte WHERE grupo IN ('militar', 'militar_nao_confirmado') GROUP BY 1, 2 HAVING count(*) >= 100 ORDER BY 1, 3 DESC""")

    tabela(con, "Só PM, por categoria", f"""
        SELECT categoria, count(*) AS vinculos,
               round(100.0 * count(*) FILTER (WHERE nullif(greatest(try_cast(rem_media AS DOUBLE), 0), 0) IS NULL) / count(*), 1) AS pct_sem_salario,
               median(try_cast(idade AS INT)) AS idade_mediana,
               round(median(try_cast(rem_media AS DOUBLE)) FILTER (WHERE try_cast(rem_media AS DOUBLE) > 0), 2) AS salario_mediano,
               median(try_cast(tempo_meses AS DOUBLE)) AS tempo_mediano_meses,
               median(try_cast(horas AS DOUBLE)) AS horas_medianas
        FROM classificada
        WHERE ({regras.ATIVO}) AND ({regras.NAO_ABANDONADO}) AND grupo IN ('militar', 'militar_nao_confirmado')
          AND substr(lpad(trim(cbo), 6, '0'), 1, 2) = '02'
        GROUP BY 1 HAVING count(*) >= 100 ORDER BY vinculos DESC""")

    so_cbo_sql = "grupo = 'militar_nao_confirmado'"
    print("\n## Efeito das opções\nrecorte | vinculos | pct_sem_salario | salario_mediano | tempo_mediano_meses")
    for nome, filtro in [
        ("militar, opção B (regra anterior)", "grupo IN ('militar', 'militar_nao_confirmado')"),
        ("militar, opção A (adotada)", "grupo = 'militar'"),
        ("servidor, opções A e B", "grupo IN ('servidor', 'servidor_cedido')"),
        ("servidor, opção C", f"grupo IN ('servidor', 'servidor_cedido') OR ({so_cbo_sql} AND tipo_vinculo IN ('30', '31'))"),
    ]:
        v = con.execute(f"""SELECT count(*), round(100.0 * count(*) FILTER (WHERE salario IS NULL) / count(*), 1),
            round(median(salario), 2), median(tempo_meses) FROM cruzado WHERE {filtro}""").fetchone()
        print(" | ".join(map(str, (nome, *v))))


if __name__ == "__main__":
    main()
