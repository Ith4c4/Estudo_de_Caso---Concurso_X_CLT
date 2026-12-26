"""Mediana do salário por tempo de casa, superior completo, no Brasil e no RJ. Só no PC.

Lê os Parquet do Brasil e grava docs/analises/tempo-de-casa.md.
"""
import sys

import duckdb

import calcular_b
import silver_local
from filtrar import RAIZ
from resultados import ESFERAS, PRIVADO, SERVIDOR, br, marcas, tabela

SAIDA = RAIZ / "docs/analises/tempo-de-casa.md"
FAIXAS = ["até 36", "37 a 60", "61 a 120", "121 a 240", "mais de 240"]
# limites contíguos: tempo_meses pode ter decimais, e 36,5 não pode ficar de fora
FAIXA_TEMPO = """CASE WHEN tempo_meses <= 36 THEN 'até 36' WHEN tempo_meses <= 60 THEN '37 a 60'
    WHEN tempo_meses <= 120 THEN '61 a 120' WHEN tempo_meses <= 240 THEN '121 a 240'
    WHEN tempo_meses > 240 THEN 'mais de 240' END"""
GRUPOS = ["privado", *ESFERAS]
LOCAIS = ["Brasil", "RJ"]


def medir(con) -> dict:
    """(local, grupo, faixa) -> (vínculos, com salário, mediana). Faixa None é tempo não informado."""
    linhas = con.execute(f"""
        WITH base AS (
            SELECT municipio, salario, {FAIXA_TEMPO} AS faixa,
                CASE WHEN grupo = '{PRIVADO}' THEN 'privado' ELSE esfera END AS quem
            FROM silver
            WHERE escolaridade = 'Superior completo'
              AND (grupo = '{PRIVADO}' OR (grupo = '{SERVIDOR}' AND esfera IN {tuple(ESFERAS)}))
        ),
        locais AS (
            SELECT 'Brasil' AS local, * FROM base
            UNION ALL SELECT 'RJ', * FROM base WHERE municipio LIKE '33%'
        )
        SELECT local, quem, faixa, count(*), count(salario), median(salario)
        FROM locais GROUP BY local, quem, faixa""").fetchall()
    return {tuple(l[:3]): tuple(l[3:]) for l in linhas}


def sem_salario(vinculos: int, com: int) -> float:
    return 100 * (vinculos - com) / vinculos


def relatorio(m: dict) -> str:
    cabecalho = ["Tempo de casa (meses)", "Privado", "Municipal", "Estadual", "Federal"]
    partes = []
    for local in LOCAIS:
        faixas = [f for f in FAIXAS + [None] if any((local, g, f) in m for g in GRUPOS)]
        salarios, vinculos, faltas, avisos = [], [], [], []
        for f in faixas:
            nome = f or "não informado"
            celulas = [m.get((local, g, f), (0, 0, None)) for g in GRUPOS]
            salarios.append([nome, *("-" if s is None else "R$ " + br(s) for _, _, s in celulas)])
            vinculos.append([nome, *(br(v) for v, _, _ in celulas)])
            faltas.append([nome, *(br(sem_salario(v, c), 1) + "%" if v else "-" for v, c, _ in celulas)])
            for g, (v, c, _) in zip(GRUPOS, celulas):
                aviso = marcas((c, sem_salario(v, c))) if v else ""
                if aviso:
                    avisos.append(f"- {g}, {nome}: {aviso}")
        partes.append(f"""## {local}

### Salário (mediana)
{tabela(cabecalho, salarios)}

### Vínculos
{tabela(cabecalho, vinculos)}

### Sem salário informado
{tabela(cabecalho, faltas)}

Marcas:
{chr(10).join(avisos) or "- nenhuma"}""")

    return f"""# Salário por tempo de casa (RAIS 2025, superior completo)

Gerado no PC por `src/ingestao/tempo_de_casa.py`; nada foi calculado no Databricks. Vínculos ativos em 31/12 e não abandonados, com superior completo (sem mestrado nem doutorado). Privado é o CLT de empresa que não é pública nem estatal; servidor é o estatutário, sem os cedidos. Salário é a mediana da remuneração média mensal do ano. Tempo de casa é o tempo no emprego atual em 31/12.

É uma foto de 2025: cada faixa tem pessoas diferentes. Não mostra a evolução do salário de ninguém.

Marcas: "poucos dados" abaixo de 100 vínculos com salário; "muito salário faltando" acima de 20% sem salário.

{(chr(10) * 2).join(partes)}
"""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, calcular_b.PARQUET)
    texto = relatorio(medir(con))
    SAIDA.write_text(texto, encoding="utf-8", newline="\n")
    print(texto)


if __name__ == "__main__":
    main()
