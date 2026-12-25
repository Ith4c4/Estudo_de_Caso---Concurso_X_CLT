"""Grava docs/analises/fase-b-resultados.md a partir das tabelas de calcular_b.py."""
import sys

import duckdb

import silver_local  # noqa: F401 (põe src/pipeline no caminho)
import perguntas
from filtrar import RAIZ
from medir_brasil import UFS, br

BANCO = RAIZ / "dados/brasil.duckdb"
SAIDA = RAIZ / "docs/analises/fase-b-resultados.md"
_DISPENSA = ("100.0 * sum(CASE WHEN grupo_motivo IN ('sem_justa_causa', 'justa_causa') THEN saidas ELSE 0 END) "
             "/ max(comecaram)")


def valor(v) -> str:
    if v is None:
        return "-"
    if isinstance(v, bool):
        return "sim" if v else ""
    if isinstance(v, float):
        return br(v)
    return br(v, 0) if isinstance(v, int) else str(v)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect(str(BANCO), read_only=True)
    con.execute("SET enable_progress_bar = false")
    doc = ["# Fase B: resultados calculados no PC", "",
           "RAIS 2025. Gerado por `resultados_b.py`. Salário é a mediana em R$; diferença é servidor sobre CLT privado, em %. "
           "**Direta** compara como está; **ajustada** dá ao privado a distribuição de lugar do servidor. "
           "Ganha, empata (-5% a +5%) ou perde só quando as duas concordam. Vínculos, não pessoas.", ""]

    def tabela(titulo: str, cabecalho: list[str], sql: str) -> None:
        doc.extend([f"## {titulo}", "", "| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)])
        for linha in con.execute(sql).fetchall():
            doc.append("| " + " | ".join(valor(v) for v in linha) + " |")
        doc.append("")

    uf = "CASE uf " + " ".join(f"WHEN '{c}' THEN '{s}'" for c, s in UFS.items()) + " END"
    tabela("B1. Quantos estados em cada resultado",
           ["Escolaridade", "Tempo de casa", "Resultado", "Motivo", "Estados", "Quais"],
           f"""SELECT escolaridade, tempo_casa, resultado, motivo, count(*), string_agg({uf}, ', ' ORDER BY uf)
           FROM b1_estados GROUP BY ALL ORDER BY 1, 2, 3""")
    tabela("B1. Estado por estado", ["UF", "Escolaridade", "Tempo", "Vínculos servidor", "Vínculos privado", "Servidor",
                                     "Privado", "Direta %", "Privado ajustado", "Ajustada %", "Resultado", "Motivo",
                                     "CLT prefeitura %", "Direta com CLT %", "Ajustada com CLT %", "Resultado com CLT"],
           f"""SELECT {uf}, escolaridade, tempo_casa, vinculos_servidor, vinculos_privado, salario_servidor,
           salario_privado, diferenca, salario_privado_ajustado, diferenca_ajustada, resultado, motivo, peso_clt,
           diferenca_com_clt, diferenca_ajustada_com_clt, resultado_com_clt FROM b1_estados ORDER BY 2, 3, uf""")
    tabela("B2. Profissões (até 36 meses)",
           ["Profissão", "Escolaridade", "Esfera", "Medida", "Vínculos servidor", "Vínculos privado", "Servidor",
            "Privado", "Direta %", "Privado ajustado", "Ajustada %", "Resultado", "Motivo", "Direta sem DF %",
            "Ajustada sem DF %"],
           """SELECT profissao, escolaridade, esfera, medida, vinculos_servidor, vinculos_privado, salario_servidor,
           salario_privado, diferenca, salario_privado_ajustado, diferenca_ajustada, resultado, motivo,
           diferenca_sem_df, diferenca_ajustada_sem_df FROM b2_profissoes ORDER BY medida DESC, 1, 2, 3""")
    tabela("B3. De cada 100 que começaram 2025 empregados, quantos foram mandados embora",
           ["Variante", "Contrato", "Tempo", "Escolaridade", "Grupo", "Esfera", "Começaram o ano", "Mandados embora por 100",
            "Ordem vale nos recém-chegados"],
           f"""SELECT variante, contrato, tempo_casa, escolaridade, grupo, esfera, max(comecaram), {_DISPENSA},
           bool_and(vale_nos_recem_chegados) FROM b3_desligamentos WHERE esfera <> 'nao_classificado'
           AND (contrato = 'principal' OR (variante = 'principal' AND escolaridade = 'todas'))
           GROUP BY variante, contrato, tempo_casa, escolaridade, grupo, esfera ORDER BY 1 DESC, 2 DESC, 3, 4, 5, 6""")
    tabela("B3. Federal com e sem o DF (mandados embora por 100)",
           ["Tempo", "Escolaridade", "Grupo", "Com DF", "Privado com DF", "Sem DF", "Privado sem DF", "Resultado"],
           perguntas.B3_FEDERAL.format(b3="b3_desligamentos") + " ORDER BY grupo, tempo_casa, escolaridade")
    tabela("B3. Motivos (principal, todos)", ["Grupo", "Motivo", "Por 100"],
           """SELECT grupo, grupo_motivo, 100.0 * sum(saidas) / max(comecaram) FROM b3_desligamentos
           WHERE contrato = 'principal' AND variante = 'principal' AND escolaridade = 'todas' AND tempo_casa = 'todos'
           AND (esfera = 'todas' OR grupo = 'celetista_privado') GROUP BY grupo, grupo_motivo ORDER BY 1, 3 DESC""")
    tabela("B3. Picos retirados na variante sem_picos", ["Município (código)", "Mês", "Dispensas", "Servidores"],
           "SELECT municipio, CAST(mes_desligamento AS VARCHAR), dispensas, servidores FROM picos ORDER BY dispensas DESC")
    tabela("B4. Tamanho da cidade", ["Faixa", "Escolaridade", "Tempo", "Vínculos servidor", "Vínculos privado", "Servidor",
                                     "Privado", "Direta %", "Privado ajustado", "Ajustada %", "Resultado", "Motivo"],
           """SELECT faixa, escolaridade, tempo_casa, vinculos_servidor, vinculos_privado, salario_servidor, salario_privado,
           diferenca, salario_privado_ajustado, diferenca_ajustada, resultado, motivo FROM b4_cidades
           ORDER BY 2, 3, CASE faixa WHEN 'até 20 mil' THEN 1 WHEN '20 a 100 mil' THEN 2 WHEN '100 a 500 mil' THEN 3 ELSE 4 END""")
    tabela("B4. Parte da prefeitura no emprego formal (sem o DF)",
           ["Faixa", "Efetivos %", "Comissionados %", "Temporários %", "CLT %"],
           """SELECT DISTINCT faixa, parte_efetivos, parte_comissionados, parte_temporarios, parte_clt FROM b4_cidades
           ORDER BY parte_efetivos DESC""")

    SAIDA.write_text("\n".join(doc), encoding="utf-8", newline="\n")
    print(f"gravado em {SAIDA.relative_to(RAIZ)}: {len(doc)} linhas")


if __name__ == "__main__":
    main()
