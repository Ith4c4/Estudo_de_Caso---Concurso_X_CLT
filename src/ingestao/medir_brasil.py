"""Medições do Brasil antes de calcular (tarefa 7). Lê os Parquet do PC e grava docs/analises/fase-b-medicoes.md."""
import sys
from collections import Counter

import duckdb

import silver_local
import regras
from filtrar import RAIZ

PARQUET = (RAIZ / "dados/parquet/brasil/ano=2025/*.parquet").as_posix()
SAIDA = RAIZ / "docs/analises/fase-b-medicoes.md"
# meses de casa em 1º de janeiro: desconta os meses de 2025 (até a saída, ou 12 para quem ficou)
TEMPO_1JAN = f"""({regras.TEMPO_MESES}) - CASE WHEN {regras.ATIVO} THEN 12
    ELSE try_cast(mes_desligamento AS INT) END"""
UFS = dict(zip("11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52 53 99".split(),
               "RO AC AM RR PA AP TO MA PI CE RN PB PE AL SE BA MG ES RJ SP PR SC RS MS MT GO DF NI".split()))
ESFERAS = ("municipal", "estadual", "federal")
MINIMO = 1000  # vínculos para um recorte poder ser marcado como fora do padrão do RJ


def foge(valor: float | None, base: int, rj: float | None, pontos: float) -> bool:
    return valor is not None and rj is not None and base >= MINIMO and abs(valor - rj) > pontos


def br(n: float | None, casas: int = 1) -> str:
    return "-" if n is None else f"{n:,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def pct(parte: int, todo: int) -> float | None:
    return 100 * parte / todo if todo else None


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, PARQUET)
    colunas = ["uf", "grupo", "esfera", "escolaridade", "novo", "n", "com", "g411", "cat_militar"]
    linhas = [dict(zip(colunas, l)) for l in con.execute(f"""
        SELECT substr(trim(municipio), 1, 2), grupo, esfera, escolaridade, coalesce(tempo_meses <= 36, false),
               count(*), count(salario), count(*) FILTER (WHERE trim(cbo) = '411005'),
               count(*) FILTER (WHERE natureza LIKE '1%' AND categoria IN ('307', '314'))
        FROM silver GROUP BY ALL""").fetchall()]

    def soma(campo="n", **filtro) -> int:
        return sum(l[campo] for l in linhas
                   if all(l[k] in v if isinstance(v, (set, tuple)) else l[k] == v for k, v in filtro.items()))

    servidores = ("servidor", "servidor_cedido")
    militares = ("militar", "militar_nao_confirmado")

    # âncora: o RJ tem de repetir a fase A antes de qualquer outro estado ser lido
    n_serv, n_mil = soma(uf="33", grupo=servidores), soma(uf="33", grupo="militar")
    ancora = (soma(uf="33"), n_serv, round(100 - pct(soma("com", uf="33", grupo=servidores), n_serv), 1),
              n_mil, round(100 - pct(soma("com", uf="33", grupo="militar"), n_mil), 1))
    if ancora != (4_871_282, 550_876, 10.1, 219_925, 44.5):
        raise SystemExit(f"o RJ não repete a fase A: {ancora}")
    print("RJ repete a fase A:", ancora)

    ufs = sorted({l["uf"] for l in linhas} - {"99"})
    doc = ["# Fase B: medições antes de calcular", "",
           "Vínculos ativos em 31/12 e não abandonados, RAIS 2025. Gerado por `medir_brasil.py`.", "",
           f"**⚠ foge do RJ:** distância do RJ, na mesma esfera, maior que o limite escrito em cada tabela, "
           f"só em recortes com pelo menos {br(MINIMO, 0)} vínculos. Os limites foram fixados antes de ver os números.", ""]
    resumo = {}

    def tabela(nome: str, titulo: str, pontos: float, medida, esferas=ESFERAS) -> None:
        """medida(uf, esfera) devolve (parte, todo)."""
        rj = {e: pct(*medida("33", e)) for e in esferas}
        doc.extend([f"## {titulo} (⚠ a mais de {pontos} pontos do RJ)", "",
                    "| UF | " + " | ".join(f"{e} % | {e} base" for e in esferas) + " |",
                    "|---|" + "---:|" * (2 * len(esferas))])
        fora = []
        for uf in ufs:
            celulas = []
            for e in esferas:
                parte, todo = medida(uf, e)
                v = pct(parte, todo)
                marca = foge(v, todo, rj[e], pontos)
                if marca:
                    fora.append((uf, e, v))
                celulas += [br(v) + (" ⚠" if marca else ""), br(todo, 0)]
            doc.append(f"| {UFS[uf]} | " + " | ".join(celulas) + " |")
        doc.extend(["", "Fora do padrão: " + (", ".join(f"{UFS[u]} {e} {br(v)}%" for u, e, v in fora) or "nenhum")
                    + f". RJ: " + ", ".join(f"{e} {br(rj[e])}%" for e in esferas) + ".", ""])
        resumo[nome] = fora

    def sem_salario(**filtro):
        n = soma(**filtro)
        return n - soma("com", **filtro), n

    tabela("salario", "1. Servidor sem salário", 10, lambda u, e: sem_salario(uf=u, grupo="servidor", esfera=e))
    brasil = ", ".join(f"{e} {br(pct(*sem_salario(grupo='servidor', esfera=e)))}%" for e in ESFERAS)
    doc.extend([f"**Brasil, servidor sem salário:** {brasil}. Cedidos ficam fora, como nas comparações.", ""])
    print("Brasil sem salário:", brasil)
    tabela("salario_privado", "1b. CLT privado sem salário", 10,
           lambda u, e: sem_salario(uf=u, grupo="celetista_privado"), esferas=("nao_se_aplica",))

    doc.extend(["## 1c. Recorte da B1: servidor municipal x CLT privado", "",
                "Estados (sem o DF) com mais de 20% sem salário em um dos lados, ou menos de 100 salários.", "",
                "| Escolaridade | Tempo de casa | Mais de 20% sem salário | Menos de 100 salários |", "|---|---|---|---|"])
    for esc in ("Médio completo", "Superior completo"):
        for tempo, novo in (("todos", (True, False)), ("até 36 meses", (True,))):
            marcados, poucos = [], []
            for uf in ufs:
                if uf == "53":
                    continue
                lados = [dict(uf=uf, escolaridade=esc, novo=novo, grupo="servidor", esfera="municipal"),
                         dict(uf=uf, escolaridade=esc, novo=novo, grupo="celetista_privado")]
                if any((pct(*sem_salario(**f)) or 0) > 20 for f in lados):
                    marcados.append(UFS[uf])
                if any(soma("com", **f) < 100 for f in lados):
                    poucos.append(UFS[uf])
            resumo[f"b1 {esc} {tempo}"] = (marcados, poucos)
            doc.append(f"| {esc} | {tempo} | {', '.join(marcados) or 'nenhum'} | {', '.join(poucos) or 'nenhum'} |")
    doc.append("")

    tabela("militar_salario", "2a. Militar (duas fontes) sem salário", 20,
           lambda u, e: sem_salario(uf=u, grupo="militar", esfera=e), esferas=("estadual", "federal"))
    tabela("militar_so_cbo", "2b. Militar só pela CBO, sobre os que têm CBO militar", 10,
           lambda u, e: (soma(uf=u, esfera=e, grupo="militar_nao_confirmado"), soma(uf=u, esfera=e, grupo=militares)),
           esferas=("estadual", "federal"))

    def so_categoria(u, e):
        fora_militar = {l["grupo"] for l in linhas} - set(militares)
        so = soma("cat_militar", uf=u, esfera=e, grupo=fora_militar)
        return so, so + soma(uf=u, esfera=e, grupo=militares)

    tabela("militar_so_categoria", "2c. Militar só pela categoria (ficam como servidor ou outro grupo)", 10,
           so_categoria, esferas=("estadual", "federal"))
    tabela("cedidos", "2d. Cedidos, sobre servidores mais cedidos", 2,
           lambda u, e: (soma(uf=u, esfera=e, grupo="servidor_cedido"), soma(uf=u, esfera=e, grupo=servidores)))

    def clt(u, e):
        parte = soma(uf=u, esfera=e, grupo="celetista_publico")
        return parte, parte + soma(uf=u, esfera=e, grupo="servidor")

    tabela("clt", "3. CLT de prefeitura, sobre CLT mais efetivos (acima de 30% o estado é marcado na B1)", 10,
           clt, esferas=("municipal",))
    tabela("generica", "4. Servidores na ocupação genérica 411005", 5,
           lambda u, e: (soma("g411", uf=u, esfera=e, grupo="servidor"), soma(uf=u, esfera=e, grupo="servidor")))
    brasil_411 = pct(soma("g411", grupo="servidor", esfera="municipal"), soma(grupo="servidor", esfera="municipal"))
    doc.extend([f"**Brasil, servidores municipais em 411005: {br(brasil_411)}%** (limite da parada: 30%).", ""])

    # tempo de casa incoerente: todos os vínculos de quem começou o ano empregado, antes do filtro de ativos
    tempos = con.execute(f"""
        SELECT substr(trim(municipio), 1, 2) AS uf,
               CASE WHEN NOT ({regras.ATIVO}) THEN 'saiu' WHEN {regras.NAO_ABANDONADO} THEN 'ficou'
                    ELSE 'abandonado' END AS situacao,
               count(*), count(*) FILTER (WHERE m < -1), count(*) FILTER (WHERE m >= -1 AND m < 0),
               count(*) FILTER (WHERE m IS NULL)
        FROM (SELECT *, {TEMPO_1JAN} AS m FROM classificada WHERE try_cast(mes_admissao AS INT) = 0)
        GROUP BY ALL""").fetchall()
    total, alem, ate_1, vazio = Counter(), Counter(), Counter(), Counter()
    for uf, situacao, n, a, z, v in tempos:
        for chave in (("BR", situacao), (UFS[uf], situacao)):
            total[chave] += n
            alem[chave] += a
            ate_1[chave] += z
            vazio[chave] += v
    doc.extend(["## 5. Tempo de casa incoerente (quem começou 2025 empregado)", "",
                "| Lugar | Situação | Vínculos | De -1 a 0 (vira 0) | Abaixo de -1 (não informado) | Sem tempo | % não informado |",
                "|---|---|---:|---:|---:|---:|---:|"])
    for lugar in ("BR", "RJ"):
        for s in ("ficou", "saiu", "abandonado"):
            k = (lugar, s)
            doc.append(f"| {lugar} | {s} | {br(total[k], 0)} | {br(ate_1[k], 0)} | {br(alem[k], 0)} "
                       f"| {br(vazio[k], 0)} | {br(pct(alem[k] + vazio[k], total[k]), 2)} |")
    doc.append("")

    SAIDA.write_text("\n".join(doc), encoding="utf-8", newline="\n")
    print(f"gravado em {SAIDA.relative_to(RAIZ)}")
    for nome, valor in resumo.items():
        if nome.startswith("b1"):
            print(nome, "| marcados:", valor[0], "| poucos:", valor[1])
        else:
            print(nome, "|", len(valor), "fora:", ", ".join(f"{UFS[u]} {e} {v:.1f}" for u, e, v in valor))
    print("411005 municipal Brasil:", round(brasil_411, 2))
    acima = [UFS[u] for u in ufs if u != "53"
             and (pct(*sem_salario(uf=u, grupo="servidor", esfera="municipal")) or 0) > 20]
    print("servidor municipal com mais de 20% sem salário:", len(acima), acima)
    for k in sorted(total):
        if k[0] in ("BR", "RJ"):
            print("tempo", k, total[k], "alem", alem[k], "ate1", ate_1[k], "vazio", vazio[k])


if __name__ == "__main__":
    main()
