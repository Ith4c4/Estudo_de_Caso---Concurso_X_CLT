"""Gera a dimensão de municípios com a população estimada de 2025 do IBGE e confere a ligação com a RAIS.

Baixar antes para dados/brutos/ibge/:
https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.ods
"""
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

from filtrar import RAIZ

ODS = RAIZ / "dados/brutos/ibge/estimativa_dou_2025.ods"
DESTINO = RAIZ / "dados/parquet/dimensoes/dim_municipio.parquet"
REGIOES = {"1": "Norte", "2": "Nordeste", "3": "Sudeste", "4": "Sul", "5": "Centro-Oeste"}
_NS = {"t": "urn:oasis:names:tc:opendocument:xmlns:table:1.0", "x": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}


def faixa(populacao: int) -> str:
    if populacao <= 20_000:
        return "até 20 mil"
    if populacao <= 100_000:
        return "20 a 100 mil"
    return "100 a 500 mil" if populacao <= 500_000 else "acima de 500 mil"


def numero(texto: str) -> int:
    """'12.345 (1)' vira 12345: o que está entre parênteses é nota de rodapé."""
    return int(re.sub(r"\(\d+\)|[.\s]", "", texto))


def municipios(linhas: list[list[str]]) -> list[dict]:
    saida = []
    for linha in linhas:
        if len(linha) < 5 or not (re.fullmatch(r"\d{2}", linha[1]) and re.fullmatch(r"\d{5}", linha[2])):
            continue
        uf, populacao = linha[1], numero(linha[4])
        # o quinto dígito do município é o verificador, que a RAIS não usa
        saida.append({"municipio": uf + linha[2][:4], "uf": uf, "regiao": REGIOES[uf[0]], "nome": linha[3],
                      "populacao": populacao, "faixa": faixa(populacao)})
    return saida


def abas() -> dict[str, list[list[str]]]:
    raiz = ET.fromstring(zipfile.ZipFile(ODS).read("content.xml"))
    tabela, linha_tag, repetidas = (f"{{{_NS['t']}}}{n}" for n in ("table", "table-row", "number-columns-repeated"))
    saida = {}
    for aba in raiz.iter(tabela):
        linhas = []
        for linha in aba.iter(linha_tag):
            celulas = []
            for c in linha:
                texto = " ".join("".join(p.itertext()) for p in c.findall("x:p", _NS)).strip()
                celulas += [texto] * min(int(c.get(repetidas, "1")), 10)  # o fim da linha repete milhares de vazias
            linhas.append(celulas)
        saida[aba.get(f"{{{_NS['t']}}}name")] = linhas
    return saida


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    planilha = abas()
    dim = municipios(planilha["Municípios"])
    if len({m["municipio"] for m in dim}) != len(dim):
        raise SystemExit("código de 6 dígitos repetido")

    # a outra aba lista Brasil, regiões e, na ordem dos códigos, as 27 UFs
    totais = [numero(l[1]) for l in planilha["BRASIL_E_UFs"]
              if len(l) > 1 and l[0] not in ("Brasil", *REGIOES.values()) and re.match(r"[\d.]+", l[1])]
    soma = Counter()
    for m in dim:
        soma[m["uf"]] += m["populacao"]
    if [soma[uf] for uf in sorted(soma)] != totais:
        raise SystemExit(f"soma dos municípios difere do total por UF: {sorted(soma.items())} x {totais}")

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(pa.Table.from_pylist(dim), DESTINO)
    print(f"{len(dim)} municípios, {sum(soma.values())} habitantes, {len(soma)} UFs")

    # todas as linhas da RAIS, inclusive inativos: a B3 usa essas também
    arquivos = (RAIZ / "dados/parquet/brasil/ano=2025/*.parquet").as_posix()
    sem_par = duckdb.connect().execute(f"""
        SELECT trim(municipio) AS municipio, count(*) AS vinculos
        FROM read_parquet('{arquivos}', hive_partitioning = false)
        WHERE substr(trim(municipio), 1, 2) <> '99'
          AND trim(municipio) NOT IN (SELECT municipio FROM read_parquet('{DESTINO.as_posix()}'))
        GROUP BY 1 ORDER BY 2 DESC""").fetchall()
    print("sem par no IBGE:", sem_par or "nenhum")
    sys.exit(1 if sem_par else 0)


if __name__ == "__main__":
    main()
