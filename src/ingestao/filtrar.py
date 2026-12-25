"""Filtra UF e colunas da RAIS e grava Parquet, sem descompactar o .7z em disco."""
import argparse
import os
import subprocess
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import BinaryIO

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pv
import pyarrow.parquet as pq

from colunas import CODIFICACAO, COLUNAS, SEPARADOR

RAIZ = Path(__file__).resolve().parents[2]
SEVENZIP = os.environ.get("SEVENZIP", r"C:\Program Files\7-Zip\7z.exe")
REGIOES = ("CENTRO_OESTE", "MG_ES_RJ", "NI", "NORDESTE", "NORTE", "SP", "SUL")


ESQUEMA = pa.schema([(nome, pa.string()) for nome in COLUNAS] + [("ano", pa.int16())])


def lotes(origem: BinaryIO) -> Iterator[pa.Table]:
    """O CSV aos pedaços, só com as colunas do projeto, como texto e com os nomes internos."""
    reais = list(COLUNAS.values())
    leitor = pv.open_csv(
        pa.input_stream(origem, compression=None),
        read_options=pv.ReadOptions(encoding=CODIFICACAO, block_size=16 << 20),
        parse_options=pv.ParseOptions(delimiter=SEPARADOR),
        convert_options=pv.ConvertOptions(include_columns=reais, strings_can_be_null=False,
                                          column_types={c: pa.string() for c in reais}),
    )
    for lote in leitor:
        yield pa.Table.from_batches([lote]).rename_columns(list(COLUNAS))


def com_ano(tabela: pa.Table, ano: int) -> pa.Table:
    return tabela.append_column("ano", pa.array([ano] * tabela.num_rows, pa.int16()))


def filtrar(origem: BinaryIO, destino: Path, ano: int, uf: str = "33", limite: int | None = None) -> int:
    """Grava as linhas da UF. Devolve quantas gravou."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_suffix(".parcial")
    total = 0
    try:
        with pq.ParquetWriter(parcial, ESQUEMA) as escritor:
            for tabela in lotes(origem):
                tabela = tabela.filter(pc.starts_with(pc.utf8_trim_whitespace(tabela["municipio"]), uf))
                if limite is not None:
                    tabela = tabela.slice(0, limite - total)
                if tabela.num_rows:
                    escritor.write_table(com_ano(tabela, ano))
                    total += tabela.num_rows
                if limite is not None and total >= limite:
                    break
        if not total:
            raise ValueError(f"nenhuma linha com município começando por {uf}")
        parcial.replace(destino)
    finally:
        parcial.unlink(missing_ok=True)
    return total


def separar_por_uf(origem: BinaryIO, pasta: Path, ano: int, regiao: str,
                   terminou: Callable[[], bool] = lambda: True) -> dict[str, int]:
    """Um Parquet por UF (os dois primeiros dígitos do município). A região vai no nome
    para uma não apagar a parte de outra. Só ganham o nome final se tudo der certo."""
    pasta.mkdir(parents=True, exist_ok=True)
    escritores, totais = {}, Counter()
    try:
        for tabela in lotes(origem):
            ufs = pc.utf8_slice_codeunits(pc.utf8_trim_whitespace(tabela["municipio"]), 0, 2)
            for uf in pc.unique(ufs).to_pylist():
                if len(uf) != 2 or not uf.isdigit():
                    raise ValueError(f"município sem código de UF: {uf!r}")
                parte = tabela.filter(pc.equal(ufs, uf))
                if uf not in escritores:
                    escritores[uf] = pq.ParquetWriter(pasta / f"vinculos_{uf}_{regiao}.parcial", ESQUEMA)
                escritores[uf].write_table(com_ano(parte, ano))
                totais[uf] += parte.num_rows
        for escritor in escritores.values():
            escritor.close()
        if not totais:
            raise ValueError("o arquivo não tem nenhuma linha")
        if not terminou():
            raise ValueError("o 7-Zip terminou com erro: o resultado não foi gravado")
        for uf in escritores:
            (pasta / f"vinculos_{uf}_{regiao}.parcial").replace(pasta / f"vinculos_{uf}_{regiao}.parquet")
    finally:
        for uf, escritor in escritores.items():
            escritor.close()
            (pasta / f"vinculos_{uf}_{regiao}.parcial").unlink(missing_ok=True)
    return dict(sorted(totais.items()))


def main() -> None:
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--ano", type=int, required=True)
    args.add_argument("--uf", default="33")
    args.add_argument("--limite", type=int)
    args.add_argument("--regiao", choices=REGIOES, help="separa o arquivo da região em um Parquet por UF")
    a = args.parse_args()

    if a.regiao:
        origem = RAIZ / "dados" / "brutos" / str(a.ano) / f"RAIS_VINC_PUB_{a.regiao}.7z"
        if a.limite is not None or not origem.exists():
            raise SystemExit(f"--regiao não aceita --limite e o arquivo precisa existir: {origem}")
        processo = subprocess.Popen([SEVENZIP, "e", "-so", str(origem)], stdout=subprocess.PIPE)
        try:
            totais = separar_por_uf(processo.stdout, RAIZ / "dados" / "parquet" / "brasil" / f"ano={a.ano}",
                                    a.ano, a.regiao, terminou=lambda: processo.wait() == 0)
        finally:
            processo.kill()
        print(a.regiao, totais, "total", sum(totais.values()))
        return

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
