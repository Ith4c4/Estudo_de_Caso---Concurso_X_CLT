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
    ordens, subtitulos = {}, {}
    for item in painel["pages"][0]["layout"]:
        w = item["widget"]
        if w.get("spec", {}).get("widgetType") == "bar":
            subtitulos[w["name"]] = w["spec"]["frame"]["description"]
            e = w["spec"]["encodings"]
            eixo = e["y"] if w["name"] == "tempo" else e["x"]  # tempo tem barras horizontais
            ordens[w["name"]] = eixo["scale"]["sort"]["orderedValues"]

    erros, rotulos = [], {}

    def confere(onde, esperado, obtido):
        ok = esperado == obtido if isinstance(esperado, str) else igual(esperado, obtido)
        print(f"{onde} | gold {esperado} | painel {obtido}" + ("" if ok else "  DIVERGE"))
        if not ok:
            erros.append(onde)

    for l in linhas_do_painel(sql["salario"], ["escolaridade", "quem", "tipo", "rotulo", "salario", "vinculos", "pct"]):
        filtros = {"escolaridade": l["escolaridade"], "tempo": "ate_36_meses"}
        g, p = servidor_ou_privado(l["quem"], **filtros), pc("celetista_privado", **filtros)
        dif = "" if l["quem"] == "Privado" else f": {round((g['salario'] / p['salario'] - 1) * 100):+d}%"
        nome = f"{l['escolaridade']} {l['quem']}"
        confere(nome + " salário", g["salario"], l["salario"])
        confere(nome + " vínculos", g["vinculos"], l["vinculos"])
        confere(nome + " % sem salário", g["pct_sem_salario"], l["pct"])
        confere(nome + " rótulo", f"{l['quem']}{dif} ({br(g['vinculos'])} vínculos)", l["rotulo"])
        grafico = "salario-superior" if l["escolaridade"] == "Superior completo" else "salario-medio"
        rotulos.setdefault(grafico, set()).add(l["quem"])
        # o subtítulo tem percentual e contagem escritos à mão; os avisos só aparecem na dica
        trechos = [f"{l['quem'].lower()} {br(g['vinculos'])}"] + ([f"{l['quem'].lower()} {dif[2:]}"] if dif else [])
        for trecho in trechos:
            confere(f"{nome} subtítulo", trecho, trecho if trecho in subtitulos[grafico] else subtitulos[grafico])
        confere(nome + " sem aviso escondido", "ok",
                "aviso no rótulo" if "poucos dados" in l["rotulo"] or "faltando" in l["rotulo"] else "ok")

    passos = {"Todo mundo": ("todas", "todos"), "Mesma escolaridade": (None, "todos"),
              "Até 36 meses": (None, "ate_36_meses")}
    colunas = ["nivel", "passo", "rotulo", "diferenca", "vs", "vp"]
    for l in linhas_do_painel(sql["compara"], colunas):
        escolaridade, tempo = passos[l["passo"]]
        filtros = {"escolaridade": escolaridade or l["nivel"], "tempo": tempo}
        s, r = pc("servidor", **filtros), pc("celetista_privado", **filtros)
        nome = f"{l['nivel']} {l['passo']}"
        confere(nome + " diferença", s["salario"] / r["salario"] - 1, l["diferenca"])
        confere(nome + " vínculos", f"{br(s['vinculos'])} / {br(r['vinculos'])}",
                f"{br(int(l['vs']))} / {br(int(l['vp']))}")
        grafico = "compara-superior" if l["nivel"] == "Superior completo" else "compara-medio"
        rotulos.setdefault(grafico, set()).add(l["rotulo"])
        contagem = f"{l['passo'].lower()} {br(s['vinculos'])} x {br(r['vinculos'])}"
        confere(nome + " subtítulo", contagem, contagem if contagem in subtitulos[grafico] else subtitulos[grafico])

    for l in linhas_do_painel(sql["tempo"], ["quem", "tipo", "rotulo", "anos", "vinculos"]):
        g = servidor_ou_privado(l["quem"])
        confere(f"tempo {l['quem']} anos", round(g["tempo_meses"] / 12, 1), l["anos"])
        confere(f"tempo {l['quem']} vínculos", g["vinculos"], l["vinculos"])
        rotulos.setdefault("tempo", set()).add(l["rotulo"])

    # a ordem das barras é escrita no arquivo: todo rótulo da consulta precisa estar nela
    for grafico, ordem in ordens.items():
        confere(f"{grafico} ordem das barras", " | ".join(sorted(ordem)), " | ".join(sorted(rotulos.get(grafico, []))))

    # números escritos à mão nos textos
    base = {"escolaridade": "Superior completo", "tempo": "ate_36_meses"}
    privado = pc("celetista_privado", **base)["salario"]
    dif = {e: round((pc("servidor", esfera=e, **base)["salario"] / privado - 1) * 100)
           for e in ["federal", "estadual", "municipal"]}
    parte = pc("servidor", esfera="municipal", **base)["vinculos"] / pc("servidor", **base)["vinculos"]
    nomes = ["municipal", "estadual", "federal", "parte_municipal"]
    topo = linhas_do_painel(sql["destaque"], nomes)
    confere("topo: uma linha", "1", str(len(topo)))
    for nome in nomes:
        esperado = f"{round(parte * 100)}%" if nome == "parte_municipal" else f"{dif[nome]:+d}%"
        confere(f"topo {nome}", esperado, topo[0][nome])
    anos = [pc("servidor", esfera=e)["tempo_meses"] / 12 for e in ["municipal", "estadual", "federal"]]
    confere("título do tempo", "14 19 2",
            f"{round(min(anos))} {round(max(anos))} {round(pc('celetista_privado')['tempo_meses'] / 12)}")
    sem = [round(pc(g)["pct_sem_salario"]) for g in ["servidor", "celetista_privado"]]
    confere("limitações: % sem salário", "10 8", " ".join(map(str, sem)))

    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(erros) if erros else "Nenhuma divergência."))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
