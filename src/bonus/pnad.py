"""Bônus: lê os microdados da PNAD Contínua (4º tri de 2025) e grava o Parquet dos cinco grupos.

Uma linha por entrevistado, pelo trabalho principal. Códigos do dicionário oficial do IBGE.
"""
import re
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

RAIZ = Path(__file__).resolve().parents[2]
PASTA = RAIZ / "dados/brutos/pnadc"
SAIDA = RAIZ / "dados/parquet/bonus/trabalhadores.parquet"
DADOS, LAYOUT = "PNADC_042025.txt", "input_PNADC_trimestral.txt"
REPLICAS = [f"V1028{i:03d}" for i in range(1, 201)]
TEXTOS = ["UF", "V4012", "V4014", "V4019", "V4028", "VD3004", "VD4009"]
NUMEROS = ["V4039", "VD4016", "V1028"]

GRUPOS = ["Servidor estatutário", "CLT privado", "Sem carteira privado",
          "Conta própria com CNPJ", "Conta própria sem CNPJ"]
FORA = ["Trabalhador doméstico", "Público não estatutário", "Empregador", "Familiar auxiliar", "Militar"]
ESCOLARIDADE = {"5": "Médio completo", "7": "Superior completo"}
ESFERA = {"1": "federal", "2": "estadual", "3": "municipal"}
COLUNAS = ["grupo", "escolaridade", "esfera", "uf", "renda_mes", "horas_semana", "renda_hora", "peso"]


def ler(pasta: Path = PASTA, replicas: bool = False) -> dict[str, np.ndarray]:
    """As variáveis usadas, só dos ocupados. As posições vêm do layout oficial. Número em branco vira NaN."""
    layout = {nome: (int(inicio) - 1, int(tamanho)) for inicio, nome, tamanho in re.findall(
        r"^\s*@(\d+)\s+(\w+)\s+\$?(\d+)\.", (pasta / LAYOUT).read_text(encoding="latin-1"), re.M)}
    fim = max(inicio + tamanho for inicio, tamanho in layout.values())
    with (pasta / DADOS).open("rb") as f:
        linha = len(f.readline())
    campos = {c: (f"S{layout[c][1]}", layout[c][0]) for c in ["VD4002", *TEXTOS, *NUMEROS]}
    campos["fim"] = (f"S{linha - fim}", fim)
    if replicas:
        inicio = layout[REPLICAS[0]][0]
        if [layout[r] for r in REPLICAS] != [(inicio + 15 * i, 15) for i in range(200)]:
            raise ValueError("os 200 pesos de replicação não estão em sequência no layout")
        campos["replicas"] = (("S15", 200), inicio)
    # largura fixa: o arquivo é uma matriz de registros, e o numpy recusa se sobrar pedaço de linha
    dados = np.memmap(pasta / DADOS, mode="r", dtype=np.dtype(
        {"names": list(campos), "formats": [f for f, _ in campos.values()],
         "offsets": [o for _, o in campos.values()], "itemsize": linha}))
    if not np.isin(dados["fim"], [b"\r\n", b"\n"]).all():
        raise ValueError("há linha com tamanho diferente do layout")
    dados = dados[dados["VD4002"] == b"1"]
    d = {c: np.char.strip(dados[c]).astype(str) for c in TEXTOS}
    for c in NUMEROS:
        texto = np.char.strip(dados[c])
        d[c] = np.where(texto == b"", b"nan", texto).astype(float)
    if replicas:
        d["replicas"] = dados["replicas"].astype(float)
    return d


def categoria(d: dict[str, np.ndarray]) -> np.ndarray:
    """O grupo, ou o motivo de ficar fora. Cada ocupado tem que cair em exatamente uma."""
    situacao = d["VD4009"]
    conta_propria = situacao == "09"
    regras = [
        (d["V4012"] == "4") & (d["V4028"] == "1"),
        situacao == "01",
        situacao == "02",
        conta_propria & (d["V4019"] == "1"),
        conta_propria & (d["V4019"] == "2"),
        np.isin(situacao, ["03", "04"]),
        np.isin(situacao, ["05", "06"]),
        situacao == "08",
        situacao == "10",
        d["V4012"] == "2",
    ]
    if (sum(r.astype(int) for r in regras) != 1).any():
        raise ValueError("há ocupado sem categoria ou em mais de uma")
    return np.select(regras, GRUPOS + FORA, default="")


def renda_hora(d: dict[str, np.ndarray]) -> np.ndarray:
    return d["VD4016"] / (d["V4039"] * 52 / 12)  # a mesma conta de regras.SALARIO_HORA


def tabela(d: dict[str, np.ndarray]) -> pa.Table:
    grupo = categoria(d)
    dentro = np.isin(grupo, GRUPOS)
    hora = renda_hora(d)[dentro]
    d = {c: d[c][dentro] for c in TEXTOS + NUMEROS}
    grupo = grupo[dentro]
    servidor = grupo == GRUPOS[0]
    return pa.table({
        "grupo": grupo.tolist(),
        "escolaridade": [ESCOLARIDADE.get(e, "Outros") for e in d["VD3004"]],
        "esfera": [ESFERA[e] if s else None for e, s in zip(d["V4014"], servidor)],
        "uf": d["UF"].tolist(),
        "renda_mes": pa.array(d["VD4016"], from_pandas=True).cast(pa.int32()),
        "horas_semana": pa.array(d["V4039"], from_pandas=True).cast(pa.int32()),
        "renda_hora": pa.array(hora, from_pandas=True),
        "peso": np.rint(d["V1028"]).astype("int64"),
    }, schema=pa.schema([
        ("grupo", pa.string()), ("escolaridade", pa.string()), ("esfera", pa.string()), ("uf", pa.string()),
        ("renda_mes", pa.int32()), ("horas_semana", pa.int32()), ("renda_hora", pa.float64()), ("peso", pa.int64())]))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    t = tabela(ler())
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(t, SAIDA)
    print(f"{t.num_rows} entrevistados em {SAIDA.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
