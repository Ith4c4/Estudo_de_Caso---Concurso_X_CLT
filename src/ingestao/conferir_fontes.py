"""Compara os arquivos baixados com o SHA-256 dos que o estudo usou, em docs/fontes.csv.

Uso: conferir_fontes.py [pasta ...]. Sem pasta, confere todos. Sai com erro se algum mudou ou falta.
"""
import csv
import hashlib
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def situacao(caminho: Path, sha256: str) -> str:
    if not caminho.is_file():
        return "falta"
    with caminho.open("rb") as f:
        return "bate" if hashlib.file_digest(f, "sha256").hexdigest() == sha256 else "mudou"  # lê em pedaços


def conferir(lista: Path, raiz: Path, pastas: list[str] = []) -> list[tuple[str, str]]:
    with lista.open(encoding="utf-8", newline="") as f:
        linhas = [l for l in csv.DictReader(f)
                  if not pastas or any(Path(l["arquivo"]).is_relative_to(p) for p in pastas)]
    if not linhas:
        raise SystemExit(f"Nenhum arquivo da lista está em: {', '.join(pastas)}")
    return [(l["arquivo"], situacao(raiz / l["arquivo"], l["sha256"])) for l in linhas]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    resultado = conferir(RAIZ / "docs/fontes.csv", RAIZ, sys.argv[1:])
    for arquivo, como in resultado:
        print(f"{como:5}  {arquivo}")
    sys.exit(any(como != "bate" for _, como in resultado))


if __name__ == "__main__":
    main()
