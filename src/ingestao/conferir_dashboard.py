"""Roda cada consulta do dashboard no Databricks e confere os números com a gold calculada no PC.

Sai com erro se algo divergir. Mesmas exigências do conferir.py.
"""
import json
import sys
from collections import Counter

import duckdb

import calcular_b

import silver_local
import regras
from conferir import igual, no_databricks
from filtrar import RAIZ

PAINEL = RAIZ / "src/dashboard/rais_concurso.lvdash.json"


def linhas_do_painel(sql: str, colunas: list[str]) -> list[dict]:
    """Roda a consulta do dataset como o painel rodaria; os apelidos preservam a ordem no CLI."""
    consulta = sql
    for tabela in ["indicadores", "b0_brasil", "b1_estados"]:
        consulta = consulta.replace(tabela, f"rais_concurso.gold.{tabela}")
    apelidos = ", ".join(f"c{i:02d}" for i in range(len(colunas)))
    saida = no_databricks(f"SELECT * FROM ({consulta}) AS t({apelidos})")
    return [dict(zip(colunas, l)) for l in saida]


def br(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def pct(valor: float) -> str:
    return f"{'+' if round(valor) > 0 else ''}{round(valor)}%"


def paginas_do_brasil(sql: dict, confere) -> None:
    """Páginas Brasil e Estados contra as tabelas da fase B calculadas no PC (calcular_b.py)."""
    pc = duckdb.connect(str(calcular_b.BANCO), read_only=True)

    def tabela(consulta):
        cursor = pc.execute(consulta)
        return [dict(zip([d[0] for d in cursor.description], l)) for l in cursor.fetchall()]

    b0 = {(l["escolaridade"], l["esfera"].capitalize()): l for l in tabela("SELECT * FROM b0_brasil")}
    colunas = ["escolaridade", "quem", "salario", "valor_texto", "dif_texto", "novos_texto", "federal_100",
               "parecidas", "sem_df"]
    linhas = linhas_do_painel(sql["brasil"], colunas)
    confere("Brasil: barras", "8", str(len(linhas)))
    for l in linhas:
        e, quem = l["escolaridade"], l["quem"]
        privado = b0[e, "Federal"]["salario_privado"]
        g = None if quem == "Privado" else b0[e, quem]
        salario = privado if g is None else g["salario_servidor"]
        confere(f"Brasil {e} {quem} salário", salario, l["salario"])
        confere(f"Brasil {e} {quem} valor escrito", f"R$ {br(round(salario))}", l["valor_texto"])
        confere(f"Brasil {e} {quem} diferença", "referência" if g is None else pct(g["diferenca"]), l["dif_texto"])
        if g is not None:
            confere(f"Brasil {e} {quem} servidores novos", f"{br(g['vinculos_servidor'])} servidores novos", l["novos_texto"])
            confere(f"Brasil {e} {quem} ganha nas duas contas", "ganha", g["resultado"])
        total = sum(b0[e, q]["vinculos_servidor"] for q in ["Municipal", "Estadual", "Federal"])
        confere(f"Brasil {e} federal em cada 100", round(b0[e, "Federal"]["vinculos_servidor"] * 100 / total),
                l["federal_100"])
        m, est, f = (pct(b0[e, q]["diferenca_idade"]) for q in ["Municipal", "Estadual", "Federal"])
        confere(f"Brasil {e} comparação parecida",
                f"Comparando cidades e idades parecidas: municipal {m}, estadual {est}, federal {f}.", l["parecidas"])
        confere(f"Brasil {e} sem DF", f"Sem o Distrito Federal, o federal cai de {pct(b0[e, 'Federal']['diferenca'])} "
                f"para {pct(b0[e, 'Federal']['diferenca_sem_df'])}.", l["sem_df"])

    b1 = tabela("SELECT * FROM b1_estados WHERE tempo_casa = 'ate_36_meses'")
    superior = {l["uf"]: l for l in b1 if l["escolaridade"] == "Superior completo"}
    situacao = {"ganha": "Ganha", "perde": "Perde", "depende": "Depende", "salario_faltando": "Falta salário",
                "empata": "Empata"}
    mapa = linhas_do_painel(sql["estados"], ["estado", "situacao"])
    confere("Estados: no mapa", str(len(superior)), str(len({l["estado"] for l in mapa})))
    confere("Estados: situações do mapa",
            str(sorted(Counter(situacao[l["resultado"]] for l in superior.values()).items())),
            str(sorted(Counter(l["situacao"] for l in mapa).items())))
    nome = {l["estado"]: l["situacao"] for l in mapa}
    for uf, estado in [("33", "Rio de Janeiro"), ("32", "Espírito Santo"), ("16", "Amapá"), ("35", "São Paulo")]:
        confere(f"Estados: {estado} no mapa", situacao[superior[uf]["resultado"]], nome.get(estado, "falta"))

    colunas = ["ganha", "perde", "depende", "falta", "total", "depende_nomes", "falta_nomes", "linha_medio",
               "nota_am", "nota_sp"]
    r = linhas_do_painel(sql["estados_resumo"], colunas)[0]
    contagem = Counter(l["resultado"] for l in superior.values())
    for coluna, resultado in [("ganha", "ganha"), ("perde", "perde"), ("depende", "depende"),
                              ("falta", "salario_faltando")]:
        confere(f"Estados: {coluna}", contagem[resultado], r[coluna])
    confere("Estados: os quatro números somam o total", len(superior), sum(int(float(r[c])) for c in colunas[:4]))
    confere("Estados: nomes que dependem", "Espírito Santo e Rio de Janeiro", r["depende_nomes"])
    confere("Estados: nome sem salário", "Amapá", r["falta_nomes"])
    medio = Counter(l["resultado"] for l in b1 if l["escolaridade"] == "Médio completo")
    confere("Estados: ensino médio",
            f"No ensino médio: {medio['ganha']} ganha, {medio['empata']} empata (Alagoas e Tocantins), "
            f"{medio['depende']} depende (Amapá, poucos salários) e {medio['salario_faltando']} falta salário (Maranhão).",
            r["linha_medio"])
    confere("Estados: nota do Amazonas", f"cai para {pct(superior['13']['diferenca_idade'])},",
            "cai para " + r["nota_am"].split("cai para ")[1].split(" ")[0])
    sp = superior["35"]
    confere("Estados: nota de São Paulo",
            f"{round(sp['peso_clt'])}% {pct(sp['diferenca'])} {pct(sp['diferenca_com_clt'])} ganha",
            " ".join([r["nota_sp"].split("Paulo, ")[1].split(" ")[0], r["nota_sp"].split("cai de ")[1].split(" ")[0],
                      r["nota_sp"].split(" para ")[1].split(" ")[0], sp["resultado_com_clt"]]))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/completo/ano=2025/vinculos.parquet").as_posix())
    con.execute(f"CREATE TEMP TABLE gold AS {regras.GOLD.format(origem='silver')}")

    def pc(grupo, escolaridade="todas", esfera="todas", tempo="todos"):
        cursor = con.execute("SELECT * FROM gold WHERE grupo = ? AND escolaridade = ? AND esfera = ? AND tempo_casa = ?",
                             [grupo, escolaridade, esfera, tempo])
        return dict(zip([d[0] for d in cursor.description], cursor.fetchone()))

    def servidor_ou_privado(quem, **filtros):
        if quem == "Privado":
            return pc("celetista_privado", **filtros)
        return pc("servidor", esfera=quem.lower(), **filtros)

    painel = json.loads(PAINEL.read_text(encoding="utf-8"))
    sql = {d["name"]: "".join(d["queryLines"]) for d in painel["datasets"]}
    erros = []

    def confere(onde, esperado, obtido):
        ok = esperado == obtido if isinstance(esperado, str) else igual(esperado, obtido)
        print(f"{onde} | gold {esperado} | painel {obtido}" + ("" if ok else "  DIVERGE"))
        if not ok:
            erros.append(onde)

    def sem_aviso(onde, rotulo):
        # os avisos de poucos dados ou salário faltando só apareceriam na dica: se surgirem, a tela precisa mostrar
        confere(onde + " sem aviso escondido", "ok",
                "aviso no rótulo" if "poucos dados" in rotulo or "faltando" in rotulo else "ok")

    def diferenca(quem, escolaridade, tempo="ate_36_meses"):
        filtros = {"escolaridade": escolaridade, "tempo": tempo}
        return servidor_ou_privado(quem, **filtros)["salario"] / pc("celetista_privado", **filtros)["salario"] - 1

    # páginas 1 e 2: colunas de salário
    colunas = ["escolaridade", "quem", "tipo", "rotulo", "salario", "vinculos", "pct", "valor_texto", "dif_texto"]
    linhas = linhas_do_painel(sql["salario"], colunas)
    confere("salário: barras", "8", str(len(linhas)))
    for l in linhas:
        g = servidor_ou_privado(l["quem"], escolaridade=l["escolaridade"], tempo="ate_36_meses")
        nome = f"{l['escolaridade']} {l['quem']}"
        dif = diferenca(l["quem"], l["escolaridade"])
        confere(nome + " salário", g["salario"], l["salario"])
        confere(nome + " valor escrito", f"R$ {br(round(g['salario']))}", l["valor_texto"])
        confere(nome + " diferença escrita", "referência" if l["quem"] == "Privado" else f"{round(dif * 100):+d}%",
                l["dif_texto"])
        sem_aviso(nome, l["rotulo"])

    # destaque da página do Rio
    partes = {l["escolaridade"]: l["parte"] for l in linhas_do_painel(sql["destaque"], ["escolaridade", "parte"])}
    for escolaridade in ["Superior completo"]:
        filtros = {"escolaridade": escolaridade, "tempo": "ate_36_meses"}
        parte = pc("servidor", esfera="municipal", **filtros)["vinculos"] / pc("servidor", **filtros)["vinculos"]
        confere(f"destaque {escolaridade}", f"{round(parte * 100)}%", partes.get(escolaridade, "falta"))

    # página 3
    passos = {"Todo mundo": ("todas", "todos"), "Mesma escolaridade": (None, "todos"),
              "Até 36 meses": (None, "ate_36_meses")}
    for l in linhas_do_painel(sql["compara"], ["nivel", "passo", "rotulo", "diferenca", "vs", "vp"]):
        escolaridade, tempo = passos[l["passo"]]
        filtros = {"escolaridade": escolaridade or l["nivel"], "tempo": tempo}
        s, r = pc("servidor", **filtros), pc("celetista_privado", **filtros)
        nome = f"{l['nivel']} {l['passo']}"
        confere(nome + " diferença", s["salario"] / r["salario"] - 1, l["diferenca"])
        sem_aviso(nome, l["rotulo"])
    for l in linhas_do_painel(sql["tempo"], ["quem", "tipo", "rotulo", "anos", "vinculos"]):
        confere(f"tempo {l['quem']} anos", round(servidor_ou_privado(l["quem"])["tempo_meses"] / 12, 1), l["anos"])

    # página 4: contagens e números escritos nos textos
    grupos = {"todos": ("todas", "todos"), "superior": ("Superior completo", "todos"),
              "superior_novos": ("Superior completo", "ate_36_meses"),
              "medio_novos": ("Médio completo", "ate_36_meses")}
    contagens = linhas_do_painel(sql["contagens"], ["quem", *grupos])
    confere("contagens: grupos", "Estadual Federal Municipal Privado", " ".join(sorted(l["quem"] for l in contagens)))
    for l in contagens:
        for coluna, (escolaridade, tempo) in grupos.items():
            g = servidor_ou_privado(l["quem"], escolaridade=escolaridade, tempo=tempo)
            confere(f"vínculos {l['quem']} {coluna}", br(g["vinculos"]), l[coluna])
    sem = [round(pc(g)["pct_sem_salario"]) for g in ["servidor", "celetista_privado"]]
    confere("limitações: % sem salário", "10 8", " ".join(map(str, sem)))

    paginas_do_brasil(sql, confere)

    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(erros) if erros else "Nenhuma divergência."))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
