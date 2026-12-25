"""Roda cada consulta do dashboard no Databricks e confere os números com a gold calculada no PC.

Sai com erro se algo divergir. Mesmas exigências do conferir.py.
"""
import json
import sys

import duckdb

import silver_local
import regras
from conferir import igual, no_databricks
from filtrar import RAIZ

PAINEL = RAIZ / "src/dashboard/rais_concurso.lvdash.json"


def linhas_do_painel(sql: str, colunas: list[str]) -> list[dict]:
    """Roda a consulta do dataset como o painel rodaria; os apelidos preservam a ordem no CLI."""
    consulta = sql.replace("indicadores", "rais_concurso.gold.indicadores")
    apelidos = ", ".join(f"c{i:02d}" for i in range(len(colunas)))
    saida = no_databricks(f"SELECT * FROM ({consulta}) AS t({apelidos})")
    return [dict(zip(colunas, l)) for l in saida]


def br(n: int) -> str:
    return f"{n:,}".replace(",", ".")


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
    confere("título da página 2: médio ganha nas três esferas", "sim",
            "sim" if all(diferenca(e, "Médio completo") > 0 for e in ["Municipal", "Estadual", "Federal"]) else "não")

    # destaques das páginas 1 e 2
    partes = {l["escolaridade"]: l["parte"] for l in linhas_do_painel(sql["destaque"], ["escolaridade", "parte"])}
    for escolaridade in ["Superior completo", "Médio completo"]:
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

    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(erros) if erros else "Nenhuma divergência."))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
