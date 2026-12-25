"""Primeira resposta do projeto: servidor x celetista privado, lida da gold no Databricks."""
import re
import sys

import silver_local  # noqa: F401  (põe src/pipeline no caminho)
import regras
from conferir import GOLD, no_databricks
from filtrar import RAIZ

SERVIDOR, PRIVADO = "servidor", "celetista_privado"
MINIMO_COM_SALARIO, MAXIMO_SEM_SALARIO = 100, 20.0
ESFERAS = ["municipal", "estadual", "federal"]
ESCOLARIDADES = re.findall(r"THEN '([^']+)'", regras.ESCOLARIDADE) + ["ignorada"]


def br(valor, casas: int = 0, sinal: bool = False) -> str:
    if valor is None:
        return "-"
    texto = f"{valor:{'+' if sinal else ''},.{casas}f}"
    return texto.replace(",", "x").replace(".", ",").replace("x", ".")


def marcas(*lados: tuple) -> str:
    """Cada lado é (com_salario, pct_sem_salario); uma diferença herda as marcas dos dois."""
    avisos = []
    if any(com < MINIMO_COM_SALARIO for com, _ in lados):
        avisos.append("poucos dados")
    if any(sem > MAXIMO_SEM_SALARIO for _, sem in lados):
        avisos.append("muito salário faltando")
    return "; ".join(avisos)


def ler_gold() -> dict:
    """(grupo, escolaridade, esfera) -> medidas já numéricas."""
    medidas = ["vinculos", "com_salario", "pct_sem_salario", "salario", "salario_hora", "tempo_meses"]
    colunas = ["grupo", "escolaridade", "esfera"] + medidas
    apelidos = ", ".join(f"c{i:02d}" for i in range(len(colunas)))
    linhas = no_databricks(f"SELECT * FROM (SELECT {', '.join(colunas)} FROM {GOLD} "
                           f"WHERE tempo_casa = 'todos' AND grupo IN ('{SERVIDOR}', '{PRIVADO}')) AS t({apelidos})")
    return {tuple(l[:3]): {m: None if v in ("", None) else float(v) for m, v in zip(medidas, l[3:])}
            for l in linhas}


def lado(r: dict) -> tuple:
    return r["com_salario"], r["pct_sem_salario"]


def diferenca(a, b, casas: int = 2) -> list[str]:
    """Diferença em valor e em % sobre o segundo (o celetista privado)."""
    if a is None or b is None:
        return ["-", "-"]
    return [br(a - b, casas, sinal=True), br(100 * (a - b) / b, 1, sinal=True) + "%" if b else "-"]


def tabela(cabecalho: list[str], linhas: list[list[str]]) -> str:
    partes = ["| " + " | ".join(cabecalho) + " |", "|" + "---|" * len(cabecalho)]
    return "\n".join(partes + ["| " + " | ".join(l) + " |" for l in linhas])


def relatorio(g: dict) -> str:
    s, p = g[SERVIDOR, "todas", "todas"], g[PRIVADO, "todas", "todas"]

    def linha_total(nome, r):
        return [nome, br(r["vinculos"]), br(r["pct_sem_salario"], 1) + "%", br(r["salario"], 2),
                br(r["salario_hora"], 2), br(r["tempo_meses"], 1), marcas(lado(r))]

    total = [linha_total("Servidor", s), linha_total("Celetista privado", p),
             ["Diferença", "-", "-", " / ".join(diferenca(s["salario"], p["salario"])),
              " / ".join(diferenca(s["salario_hora"], p["salario_hora"])),
              br(s["tempo_meses"] - p["tempo_meses"], 1, sinal=True), marcas(lado(s), lado(p))]]

    salarios, outros = [], []
    for e in ESCOLARIDADES:
        a, b = g.get((SERVIDOR, e, "todas")), g.get((PRIVADO, e, "todas"))
        if not a or not b:
            continue
        aviso = marcas(lado(a), lado(b))
        salarios.append([e, br(a["vinculos"]), br(b["vinculos"]), br(a["pct_sem_salario"], 1) + "%",
                         br(b["pct_sem_salario"], 1) + "%", br(a["salario"], 2), br(b["salario"], 2),
                         *diferenca(a["salario"], b["salario"]), aviso])
        outros.append([e, br(a["salario_hora"], 2), br(b["salario_hora"], 2),
                       *diferenca(a["salario_hora"], b["salario_hora"]), br(a["tempo_meses"], 1),
                       br(b["tempo_meses"], 1), br(a["tempo_meses"] - b["tempo_meses"], 1, sinal=True), aviso])

    esferas = []
    for e in ["todas", "Superior completo"]:
        b = g[PRIVADO, e, "todas"]
        for esfera in ESFERAS:
            a = g[SERVIDOR, e, esfera]
            esferas.append([e, esfera, br(a["vinculos"]), br(a["pct_sem_salario"], 1) + "%", br(a["salario"], 2),
                            br(a["salario_hora"], 2), br(a["tempo_meses"], 1),
                            diferenca(a["salario"], b["salario"])[1], marcas(lado(a), lado(b))])
        esferas.append([e, "privado (referência)", br(b["vinculos"]), br(b["pct_sem_salario"], 1) + "%",
                        br(b["salario"], 2), br(b["salario_hora"], 2), br(b["tempo_meses"], 1), "-", marcas(lado(b))])

    return f"""# Primeira resposta: servidor x celetista privado (RAIS 2025, RJ)

Gerado por `src/ingestao/resultados.py` a partir de `rais_concurso.gold.indicadores`. Só números, sem conclusão.

Vínculos ativos em 31/12 e não abandonados. Salário é a mediana da remuneração média mensal do ano, em R$; "por hora" usa a hora contratada; tempo é o de emprego até 31/12, em meses. A diferença é servidor menos privado, e o % é sobre o privado. Marcas: "poucos dados" abaixo de {MINIMO_COM_SALARIO} vínculos com salário; "muito salário faltando" acima de {br(MAXIMO_SEM_SALARIO)}% sem salário.

## 1. Total
{tabela(["Grupo", "Vínculos", "Sem salário", "Salário", "Por hora", "Tempo", "Marca"], total)}

## 2. Por escolaridade
### Salário mensal
{tabela(["Escolaridade", "Vínculos serv.", "Vínculos priv.", "Sem sal. serv.", "Sem sal. priv.", "Servidor", "Privado", "Dif. R$", "Dif. %", "Marca"], salarios)}

### Salário por hora e tempo de emprego
{tabela(["Escolaridade", "Hora serv.", "Hora priv.", "Dif. R$", "Dif. %", "Tempo serv.", "Tempo priv.", "Dif. meses", "Marca"], outros)}

## 3. Servidor por esfera
{tabela(["Escolaridade", "Esfera", "Vínculos", "Sem salário", "Salário", "Por hora", "Tempo", "Dif. % do salário sobre o privado", "Marca"], esferas)}

"Superior completo" não inclui mestrado nem doutorado. O celetista privado não tem esfera.
"""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    texto = relatorio(ler_gold())
    (RAIZ / "docs/analises/primeira-resposta.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)


if __name__ == "__main__":
    main()
