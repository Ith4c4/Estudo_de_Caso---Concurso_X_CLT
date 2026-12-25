"""Filtra UF e colunas da RAIS e grava Parquet, sem descompactar o .7z em disco."""
import argparse
import os
import subprocess
from pathlib import Path
from typing import BinaryIO

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pv
import pyarrow.parquet as pq

from colunas import CODIFICACAO, COLUNAS, SEPARADOR

RAIZ = Path(__file__).resolve().parents[2]
SEVENZIP = os.environ.get("SEVENZIP", r"C:\Program Files\7-Zip\7z.exe")


def filtrar(origem: BinaryIO, destino: Path, ano: int, uf: str = "33", limite: int | None = None) -> int:
    """Grava as linhas da UF, só com as colunas do projeto, como texto. Devolve quantas gravou."""
    reais = list(COLUNAS.values())
    leitor = pv.open_csv(
        pa.input_stream(origem, compression=None),
        read_options=pv.ReadOptions(encoding=CODIFICACAO, block_size=16 << 20),
        parse_options=pv.ParseOptions(delimiter=SEPARADOR),
        convert_options=pv.ConvertOptions(include_columns=reais, strings_can_be_null=False,
                                          column_types={c: pa.string() for c in reais}),
    )
    esquema = pa.schema([(nome, pa.string()) for nome in COLUNAS] + [("ano", pa.int16())])
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_suffix(".parcial")
    total = 0
    try:
        with pq.ParquetWriter(parcial, esquema) as escritor:
            for lote in leitor:
                tabela = pa.Table.from_batches([lote]).rename_columns(list(COLUNAS))
                tabela = tabela.filter(pc.starts_with(pc.utf8_trim_whitespace(tabela["municipio"]), uf))
                if limite is not None:
                    tabela = tabela.slice(0, limite - total)
                if tabela.num_rows:
                    tabela = tabela.append_column("ano", pa.array([ano] * tabela.num_rows, pa.int16()))
                    escritor.write_table(tabela)
                    total += tabela.num_rows
                if limite is not None and total >= limite:
                    break
        if not total:
            raise ValueError(f"nenhuma linha com município começando por {uf}")
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)
    return total


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--ano", type=int, required=True)
    args.add_argument("--uf", default="33")
    args.add_argument("--limite", type=int)
    a = args.parse_args()

    origem = RAIZ / "dados" / "brutos" / str(a.ano) / "RAIS_VINC_PUB_MG_ES_RJ.7z"
    if a.uf not in ("31", "32", "33") or not origem.exists():
        raise SystemExit(f"este arquivo só tem MG, ES e RJ, e precisa existir: {origem}")
    pasta = "completo" if a.limite is None else "teste"
    destino = RAIZ / "dados" / "parquet" / pasta / f"ano={a.ano}" / "vinculos.parquet"
    provisorio = destino.with_name("vinculos.novo.parquet")

    processo = subprocess.Popen([SEVENZIP, "e", "-so", str(origem)], stdout=subprocess.PIPE)
    try:
        linhas = filtrar(processo.stdout, provisorio, a.ano, a.uf, a.limite)
        if a.limite is None and processo.wait() != 0:
            raise SystemExit("o 7-Zip terminou com erro: o resultado não foi gravado")
        provisorio.replace(destino)
    finally:
        processo.kill()
        provisorio.unlink(missing_ok=True)
    print(f"{linhas} linhas em {destino.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
