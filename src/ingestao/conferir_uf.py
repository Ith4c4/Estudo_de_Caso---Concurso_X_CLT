"""Vínculos analisados por UF contra a Tabela 5 do sumário executivo da RAIS 2025. Sai com erro se algo divergir.

Sem argumento, conta os Parquet do PC; com "databricks", a silver (precisa do CLI e do perfil free).
"""
import sys

import duckdb

import conferir
import regras
from filtrar import RAIZ

# "99" é o município não identificado (NI)
ESPERADO = {
    "11": 432_740, "12": 192_323, "13": 887_843, "14": 158_562, "15": 1_575_756, "16": 184_387, "17": 437_580,
    "21": 1_064_538, "22": 637_549, "23": 2_044_831, "24": 740_730, "25": 906_586, "26": 2_070_688,
    "27": 710_386, "28": 505_020, "29": 3_005_986,
    "31": 6_256_666, "32": 1_127_414, "33": 4_871_282, "35": 16_158_390,
    "41": 3_806_237, "42": 2_920_910, "43": 3_326_988,
    "50": 851_193, "51": 1_255_349, "52": 1_986_268, "53": 1_851_678,
    "99": 3_065,
}
# as colunas saem como a_uf e b_n porque o CLI as devolve em ordem alfabética
CONTAGEM = ("SELECT substr(trim(municipio), 1, 2) AS a_uf, count(*) AS b_n FROM {tabela} "
            f"WHERE ({regras.ATIVO}) AND ({regras.NAO_ABANDONADO}) GROUP BY 1 ORDER BY 1")


def divergencias(contagens: dict[str, int]) -> list[str]:
    return [f"{uf}: contado {contagens.get(uf)}, esperado {ESPERADO.get(uf)}"
            for uf in sorted(ESPERADO.keys() | contagens.keys()) if contagens.get(uf) != ESPERADO.get(uf)]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["databricks"]:
        linhas = conferir.no_databricks(CONTAGEM.format(tabela=conferir.TABELA))
    elif not sys.argv[1:]:
        arquivos = (RAIZ / "dados/parquet/brasil/ano=2025/*.parquet").as_posix()
        linhas = duckdb.connect().execute(
            CONTAGEM.format(tabela=f"read_parquet('{arquivos}', hive_partitioning = false)")).fetchall()
    else:
        raise SystemExit("uso: conferir_uf.py [databricks]")
    contagens = {str(uf): int(n) for uf, n in linhas}

    for uf, n in sorted(contagens.items()):
        print(f"{uf} | {n} | {'ok' if n == ESPERADO.get(uf) else 'DIVERGE'}")
    ruins = divergencias(contagens)
    print(f"total {sum(contagens.values())} (esperado {sum(ESPERADO.values())})")
    print("DIVERGÊNCIAS:\n" + "\n".join(ruins) if ruins else "Nenhuma divergência.")
    sys.exit(1 if ruins else 0)


if __name__ == "__main__":
    main()
