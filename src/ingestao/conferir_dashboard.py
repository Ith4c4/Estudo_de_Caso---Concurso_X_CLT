"""Roda cada consulta do dashboard no Databricks e confere os números com a gold calculada no PC.

Sai com erro se algo divergir. Mesmas exigências do conferir.py.
"""
import json
import math
import sys
from collections import Counter
from statistics import median

import duckdb

import calcular_b

import silver_local
import regras
from conferir import igual, no_databricks
from filtrar import RAIZ
from medir_brasil import UFS

PAINEL = RAIZ / "src/dashboard/rais_concurso.lvdash.json"


def linhas_do_painel(sql: str, colunas: list[str]) -> list[dict]:
    """Roda a consulta do dataset como o painel rodaria; os apelidos preservam a ordem no CLI."""
    consulta = sql
    for tabela in ["indicadores", "b0_brasil", "b1_estados", "b2_profissoes", "b3_desligamentos", "b4_cidades"]:
        consulta = consulta.replace(tabela, f"rais_concurso.gold.{tabela}")
    apelidos = ", ".join(f"c{i:02d}" for i in range(len(colunas)))
    saida = no_databricks(f"SELECT * FROM ({consulta}) AS t({apelidos})")
    return [dict(zip(colunas, l)) for l in saida]


def br(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def pct(valor: float) -> str:
    return f"{'+' if round(valor) > 0 else ''}{round(valor)}%"


def paginas_do_brasil(sql: dict, confere) -> None:
    """Páginas da fase B contra as tabelas calculadas no PC (calcular_b.py)."""
    pc = duckdb.connect(str(calcular_b.BANCO), read_only=True)

    def tabela(consulta):
        cursor = pc.execute(consulta)
        return [dict(zip([d[0] for d in cursor.description], l)) for l in cursor.fetchall()]

    b0 = {(l["escolaridade"], l["esfera"].capitalize()): l for l in tabela("SELECT * FROM b0_brasil")}
    avisos = linhas_do_painel(sql["resposta_notas"], ["sem_df", "medio", "medio_sem_df"])[0]
    fed = {e: b0[e, "Federal"] for e in ["Superior completo", "Médio completo"]}
    m, est, f = (pct(b0["Médio completo", q]["diferenca_idade"]) for q in ["Municipal", "Estadual", "Federal"])
    confere("Resposta: superior sem DF", f"Sem o Distrito Federal, o federal com faculdade cai de "
            f"{pct(fed['Superior completo']['diferenca'])} para {pct(fed['Superior completo']['diferenca_sem_df'])}.",
            avisos["sem_df"])
    confere("Resposta: médio, gente parecida", f"No ensino médio, comparando cidades e idades parecidas: municipal {m}, "
            f"estadual {est}, federal {f}.", avisos["medio"])
    confere("Resposta: médio sem DF", f"Sem o Distrito Federal, o federal com ensino médio passa de "
            f"{pct(fed['Médio completo']['diferenca'])} para {pct(fed['Médio completo']['diferenca_sem_df'])}.",
            avisos["medio_sem_df"])

    b1 = tabela("SELECT * FROM b1_estados WHERE tempo_casa = 'ate_36_meses'")
    superior = {l["uf"]: l for l in b1 if l["escolaridade"] == "Superior completo"}
    situacao = {"ganha": "Ganha", "perde": "Perde", "depende": "Depende", "salario_faltando": "Falta salário",
                "empata": "Empata"}
    mapa = {l["sigla"]: l for l in linhas_do_painel(sql["estados"], ["sigla", "linha", "coluna", "valor", "situacao", "texto"])}
    confere("Estados: quadradinhos", len(superior), len(mapa))
    for uf, l in sorted(superior.items()):
        q = mapa.get(UFS[uf], {})
        esperado = "–" if l["resultado"] == "salario_faltando" else pct(l["diferenca"])
        confere(f"Estados: {UFS[uf]}", f"{situacao[l['resultado']]} {esperado}", f"{q.get('situacao')} {q.get('texto')}")
    quantos = Counter(q["situacao"] for q in mapa.values())
    confere("Estados: o mapa não tem perde nem empata", "0 0", f"{quantos['Perde']} {quantos['Empata']}")
    confere("Estados: só o Rio dá negativo na conta direta", "RJ",
            " ".join(sorted(UFS[uf] for uf, l in superior.items() if l["diferenca"] is not None and l["diferenca"] < 0)))
    norte = [l["diferenca"] for uf, l in superior.items() if uf[0] in "12" and l["resultado"] != "salario_faltando"]
    resto = [l["diferenca"] for uf, l in superior.items() if uf[0] not in "12" and l["resultado"] != "salario_faltando"]
    confere("Estados: vantagem maior no Norte e Nordeste", "sim", "sim" if median(norte) > median(resto) else "não")

    colunas = ["ganha", "perde", "depende", "falta", "total", "depende_nomes", "falta_nomes", "linha_medio",
               "nota_am", "nota_sp", "cidade_medio", "prefeitura_nota"]
    r = linhas_do_painel(sql["estados_resumo"], colunas)[0]
    contagem = Counter(l["resultado"] for l in superior.values())
    for coluna, resultado in [("ganha", "ganha"), ("perde", "perde"), ("depende", "depende"),
                              ("falta", "salario_faltando")]:
        confere(f"Estados: {coluna}", contagem[resultado], r[coluna])
        confere(f"Estados: quadradinhos {coluna}", quantos[situacao[resultado]], r[coluna])
    confere("Estados: os quatro números somam o total", len(superior), sum(int(float(r[c])) for c in colunas[:4]))
    confere("Estados: nomes que dependem", "Espírito Santo e Rio de Janeiro", r["depende_nomes"])
    confere("Estados: nome sem salário", "Amapá", r["falta_nomes"])
    medio = Counter(l["resultado"] for l in b1 if l["escolaridade"] == "Médio completo")
    confere("Estados: ensino médio",
            f"No ensino médio, o servidor ganha em {medio['ganha']} estados, empata em {medio['empata']} "
            f"(Alagoas e Tocantins), depende em {medio['depende']} (Amapá, poucos salários) e falta salário em "
            f"{medio['salario_faltando']} (Maranhão).",
            r["linha_medio"])
    confere("Estados: nota do Amazonas", f"cai para {pct(superior['13']['diferenca_idade'])},",
            "cai para " + r["nota_am"].split("cai para ")[1].split(" ")[0])
    sp = superior["35"]
    confere("Estados: nota de São Paulo",
            f"{round(sp['peso_clt'])}% {pct(sp['diferenca'])} {pct(sp['diferenca_com_clt'])} ganha",
            " ".join([r["nota_sp"].split("Paulo, ")[1].split(" ")[0], r["nota_sp"].split("cai de ")[1].split(" ")[0],
                      r["nota_sp"].split(" para ")[1].split(" ")[0], sp["resultado_com_clt"]]))

    b4 = {(l["escolaridade"], l["faixa"]): l for l in tabela("SELECT * FROM b4_cidades WHERE tempo_casa = 'ate_36_meses'")}
    f1, f2, f3, f4 = (f"{f} {pct(b4['Médio completo', f]['diferenca'])}"
                      for f in ["até 20 mil", "20 a 100 mil", "100 a 500 mil", "acima de 500 mil"])
    confere("Cidades: nota do ensino médio", "No ensino médio, a prefeitura também paga mais em cidade de todo "
            f"tamanho: {f1}, {f2}, {f3} e {f4}.", r["cidade_medio"])
    confere("Cidades: nota dos efetivos", f"Na cidade de até 20 mil, "
            f"{round(b4['Superior completo', 'até 20 mil']['parte_efetivos'])} de cada 100 empregos formais são de "
            "servidor efetivo.", r["prefeitura_nota"])

    paginas_das_perguntas(sql, confere, tabela)
    aba_resposta(sql, confere, b0)


def aba_resposta(sql: dict, confere, b0: dict) -> None:
    """Aba Resposta: os números e as frases que afirmam um resultado, contra a b0 do PC."""
    colunas = ["escolaridade", "quem", "ordem", "salario", "valor_texto", "diferenca", "dif_texto", "parecida",
               "parecida_texto", "ponto_ini", "ponto_fim", "federal_100", "vezes_texto"]
    linhas = {(l["escolaridade"], l["quem"]): l for l in linhas_do_painel(sql["resposta"], colunas)}
    confere("Resposta: linhas", "8", str(len(linhas)))
    esferas = ["Municipal", "Estadual", "Federal"]
    for e in ["Superior completo", "Médio completo"]:
        privado = b0[e, "Federal"]["salario_privado"]
        confere(f"Resposta {e} privado", f"R$ {br(round(privado))}", linhas[e, "Privado"]["valor_texto"])
        total = sum(b0[e, q]["vinculos_servidor"] for q in esferas)
        for quem in esferas:
            g, l = b0[e, quem], linhas[e, quem]
            confere(f"Resposta {e} {quem} salário", f"R$ {br(round(g['salario_servidor']))}", l["valor_texto"])
            confere(f"Resposta {e} {quem} diferença", pct(g["diferenca"]), l["dif_texto"])
            confere(f"Resposta {e} {quem} parecida", pct(g["diferenca_idade"]), l["parecida_texto"])
            pontos = int(float(l["ponto_fim"])) - int(float(l["ponto_ini"]))
            perto = abs(pontos - g["vinculos_servidor"] * 100 / total) < 1
            confere(f"Resposta {e} {quem} pontos em 100", "ok", "ok" if perto else str(pontos))
            confere(f"Resposta {e} {quem} a vantagem existe", "ganha", g["resultado"])
        confere(f"Resposta {e} pontos somam 100", "100", str(int(float(linhas[e, "Federal"]["ponto_fim"]))))
    e = "Superior completo"
    confere("Resposta: título do federal", "quatro vezes e meia", linhas[e, "Federal"]["vezes_texto"])
    confere("Resposta: título da razão confere", "sim",
            "sim" if 4.25 <= b0[e, "Federal"]["salario_servidor"] / b0[e, "Federal"]["salario_privado"] < 4.75 else "não")
    confere("Resposta: federal em 100", str(int(float(linhas[e, "Federal"]["ponto_fim"]) - float(linhas[e, "Federal"]["ponto_ini"]))),
            str(int(float(linhas[e, "Federal"]["federal_100"]))))
    # o subtítulo da página: quem paga muito mais tem a menor parte dos novos
    confere("Resposta: federal é a menor parte e o maior salário", "Federal Federal",
            f"{min(esferas, key=lambda q: b0[e, q]['vinculos_servidor'])} {max(esferas, key=lambda q: b0[e, q]['salario_servidor'])}")


def paginas_das_perguntas(sql: dict, confere, tabela) -> None:
    """Profissões, Demissões e cidades: números e as frases que afirmam um resultado."""
    b2 = tabela("SELECT * FROM b2_profissoes WHERE esfera = 'todas'")
    linhas = linhas_do_painel(sql["profissoes"], ["medida_nome", "medida", "nome", "s", "p", "texto", "marca"])
    confere("Profissões: barras", len(b2), len(linhas))
    painel = {(l["medida"], l["nome"]): l for l in linhas}
    graus = {"Superior completo": "graduação", "Mestrado": "mestrado", "Doutorado": "doutorado"}
    for l in b2:
        nome = l["profissao"]
        if nome == "Professor universitário":
            nome += f" ({graus[l['escolaridade']]})"
        q = painel.get((l["medida"], nome), {})
        onde = f"{l['medida']} {nome}"
        confere(onde, f"{pct(l['diferenca'])} {l['resultado']}", f"{q.get('texto')} {q.get('marca')}")
        confere(onde + " servidor", l["salario_servidor"], q.get("s"))
        confere(onde + " privado", l["salario_privado"], q.get("p"))
        confere(onde + " filtro", "Por hora" if l["medida"] == "hora" else "Por mês", q.get("medida_nome"))

    def nomes(medida, resultado):
        return " | ".join(sorted({l["profissao"] for l in b2 if l["medida"] == medida and l["resultado"] == resultado}))

    profissoes = {l["profissao"] for l in b2}
    nao_ganham = {l["profissao"] for l in b2 if l["medida"] == "mensal" and l["resultado"] != "ganha"}
    r = linhas_do_painel(sql["profissoes_resumo"], ["ganham", "total", "medico_dif", "medico_valores",
                                                    "horas_privado", "horas_servidor", "doutor_mes", "doutor_hora"])[0]
    medico = next(l for l in b2 if l["profissao"] == "Médico" and l["medida"] == "mensal")
    hora = next(l for l in b2 if l["profissao"] == "Médico" and l["medida"] == "hora")
    reais = lambda v: f"{v:,.2f}".translate(str.maketrans(",.", ".,"))
    confere("Profissões: médico por hora", pct(hora["diferenca"]), r["medico_dif"])
    confere("Profissões: médico, valores", f"R$ {reais(hora['salario_servidor'])} contra "
            f"R$ {reais(hora['salario_privado'])} no privado", r["medico_valores"])
    doutor = {l["medida"]: l for l in b2 if l["profissao"] == "Professor universitário" and l["escolaridade"] == "Doutorado"}
    confere("Profissões: professor com doutorado", f"{pct(doutor['mensal']['diferenca'])} {pct(doutor['hora']['diferenca'])}",
            f"{r['doutor_mes']} {r['doutor_hora']}")
    confere("Por hora: doutorado ganha, graduação e mestrado não", "Mestrado Superior completo", " ".join(sorted(
        l["escolaridade"] for l in b2
        if l["profissao"] == "Professor universitário" and l["medida"] == "hora" and l["resultado"] != "ganha")))
    confere("Profissões: total", len(profissoes), r["total"])
    confere("Profissões: quantas ganham por mês", len(profissoes - nao_ganham), r["ganham"])
    confere("Profissões: horas do médico", f"{round(medico['horas_privado'])} {round(medico['horas_servidor'])}",
            f"{int(float(r['horas_privado']))} {int(float(r['horas_servidor']))}")
    confere("Profissões: exceção por mês", "Engenheiro civil", " | ".join(sorted(nao_ganham)))
    confere("Por hora: perde só o médico", "Médico", nomes("hora", "perde"))
    confere("Por hora: dependem", "Dentista | Engenheiro civil | Professor universitário", nomes("hora", "depende"))
    confere("Por hora: médico federal", "muda sem o DF",
            tabela("SELECT motivo FROM b2_profissoes WHERE profissao = 'Médico' AND esfera = 'federal' "
                   "AND medida = 'hora'")[0]["motivo"])

    taxas = {l["grupo"]: l["taxa"] for l in tabela(
        "SELECT grupo, 100.0 * sum(CASE WHEN grupo_motivo IN ('sem_justa_causa', 'justa_causa') THEN saidas ELSE 0 END) "
        "/ max(comecaram) AS taxa FROM b3_desligamentos WHERE tempo_casa = 'ate_36_meses' AND escolaridade = 'todas' "
        "AND contrato = 'principal' AND variante = 'principal' AND esfera IN ('todas', 'nao_se_aplica') GROUP BY grupo")}
    linhas = linhas_do_painel(sql["demissoes"], ["nome", "valor", "texto", "marca", "ordem", "menos_de", "privado"])
    confere("Demissões: barras", 5, len(linhas))
    for l in linhas:
        confere(f"Demissões: {l['nome']}", f"{taxas[l['marca']]:.1f}".replace(".", ","), str(l["texto"]).replace(".", ","))
    confere("Demissões: título", f"{math.ceil(taxas['servidor'])} {round(taxas['celetista_privado'])}",
            f"{int(float(linhas[0]['menos_de']))} {int(float(linhas[0]['privado']))}")

    b4 = tabela("SELECT * FROM b4_cidades WHERE tempo_casa = 'ate_36_meses'")
    linhas = linhas_do_painel(sql["cidades"], ["escolaridade", "faixa", "ordem", "privado", "municipal", "dif_texto",
                                               "parte", "parte_texto"])
    confere("Cidades: linhas", len(b4), len(linhas))
    painel = {(l["escolaridade"], l["faixa"]): l for l in linhas}
    for l in b4:
        e, faixa = l["escolaridade"], l["faixa"]
        q = painel[e, faixa]
        soma = sum(l[f"parte_{n}"] for n in ["efetivos", "comissionados", "temporarios", "clt"])
        confere(f"Cidades: {e} {faixa} privado", l["salario_privado"], q["privado"])
        confere(f"Cidades: {e} {faixa} municipal", l["salario_servidor"], q["municipal"])
        confere(f"Cidades: {e} {faixa} diferença", pct(l["diferenca"]), q["dif_texto"])
        confere(f"Cidades: {e} {faixa} parte da prefeitura", f"{round(soma)}%", q["parte_texto"])
        if faixa == "até 20 mil":
            confere(f"Prefeitura: mais de um terço ({e})", "sim", "sim" if soma > 100 / 3 else "não")
    confere("Cidades: prefeitura paga mais em todas", "sim", "sim" if all(l["diferenca"] > 5 for l in b4) else "não")
    superiores = {l["faixa"]: l["diferenca"] for l in b4 if l["escolaridade"] == "Superior completo"}
    confere("Cidades: com faculdade, vantagem não é maior na pequena", "sim",
            "sim" if superiores["até 20 mil"] <= min(superiores.values()) else "não")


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
    destaque = {l["escolaridade"]: l for l in linhas_do_painel(sql["destaque"], ["escolaridade", "parte_municipal",
                                                                               "parecida"])}
    b1 = duckdb.connect(str(calcular_b.BANCO), read_only=True)
    rio = b1.execute("SELECT diferenca_idade, diferenca FROM b1_estados WHERE uf = '33' AND tempo_casa = "
                     "'ate_36_meses' AND escolaridade = 'Superior completo'").fetchone()
    b1.close()
    filtros = {"escolaridade": "Superior completo", "tempo": "ate_36_meses"}
    parte = pc("servidor", esfera="municipal", **filtros)["vinculos"] / pc("servidor", **filtros)["vinculos"]
    l = destaque.get("Superior completo", {})
    confere("Rio: parte no município", f"{round(parte * 100)}%", l.get("parte_municipal", "falta"))
    confere("Rio: gente parecida", pct(rio[0]), l.get("parecida", "falta"))
    confere("Rio: título, município quase igual ao privado", "sim",
            "sim" if abs(diferenca("Municipal", "Superior completo")) < .05 else "não")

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
    curva = [s - 1 for s in (
        pc("servidor", escolaridade=e, tempo=tm)["salario"] / pc("celetista_privado", escolaridade=e, tempo=tm)["salario"]
        for e, tm in [("todas", "todos"), ("Superior completo", "todos"), ("Superior completo", "ate_36_meses")])]
    confere("Rio: a vantagem encolhe a cada passo", "sim", "sim" if curva[0] > curva[1] > curva[2] else "não")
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
