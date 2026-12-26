"""Regras do dashboard, lidas do próprio arquivo publicado."""
import json
import re

import duckdb

from filtrar import RAIZ

PAINEL = json.loads((RAIZ / "src/dashboard/rais_concurso.lvdash.json").read_text(encoding="utf-8"))
NOVAS = {"Privado": "#a3abb5", "Municipal": "#7fb2e5", "Estadual": "#2f74c0", "Federal": "#0c3b7a"}
ABAS = ["Resposta", "Estados e cidades", "Profissões", "Demissões", "Rio", "Como ler"]
PAGINAS = {p["displayName"]: {i["widget"]["name"]: i for i in p["layout"]} for p in PAINEL["pages"]}
WIDGETS = {n: i["widget"] for p in PAGINAS.values() for n, i in p.items()}
VEGA = {n: json.loads(w["spec"]["jsonSpec"]["spec"]) for n, w in WIDGETS.items() if "jsonSpec" in w.get("spec", {})}
TEXTO = "".join("".join(w["multilineTextboxSpec"]["lines"]) for w in WIDGETS.values() if "multilineTextboxSpec" in w)
ESCRITO = json.dumps(VEGA, ensure_ascii=False) + TEXTO


def nos(objeto):
    """Todos os dicionários dentro de uma especificação."""
    if isinstance(objeto, dict):
        yield objeto
        for v in objeto.values():
            yield from nos(v)
    elif isinstance(objeto, list):
        for v in objeto:
            yield from nos(v)


def sql_de(nome):
    return "".join(next(d for d in PAINEL["datasets"] if d["name"] == nome)["queryLines"])


def casas(pagina):
    return {n: tuple(i["position"][c] for c in ["x", "y", "width", "height"]) for n, i in PAGINAS[pagina].items()}


def escrito_em(pagina):
    return "".join(json.dumps(VEGA[n], ensure_ascii=False) for n in PAGINAS[pagina] if n in VEGA) + "".join(
        "".join(i["widget"].get("multilineTextboxSpec", {}).get("lines", [])) for i in PAGINAS[pagina].values())


def test_seis_abas_na_ordem_pedida():
    assert list(PAGINAS) == ABAS


def test_fontes_do_tema():
    assert PAINEL["uiSettings"]["theme"]["fontSettings"] == {
        "base": {"fontSize": 20}, "widgetTitle": {"fontSize": 26},
        "fieldTitle": {"fontSize": 18}, "fieldValue": {"fontSize": 20}}


def test_tema_claro_igual_nos_dois_modos():
    tema = PAINEL["uiSettings"]["theme"]
    for chave, cor in [("canvasBackgroundColor", "#EEF0F0"), ("widgetBackgroundColor", "#FFFFFF"),
                       ("widgetBorderColor", "#FFFFFF"), ("fontColor", "#16202E")]:
        assert tema[chave] == {"light": cor, "dark": cor}, chave
    assert tema["fontFamily"] == "Inter"
    assert not re.search(r"#E8ECF0|#AFA9EC|#EF9F27", ESCRITO, re.I)  # sobras do tema escuro


def test_todo_dataset_e_usado_e_filtra_o_tempo_de_casa():
    usados = {w["queries"][0]["query"]["datasetName"] for w in WIDGETS.values() if "queries" in w}
    assert usados == {d["name"] for d in PAINEL["datasets"]}
    for nome in usados:
        sql = sql_de(nome)
        assert "tempo_casa" in sql or "b0_brasil" in sql or "b2_profissoes" in sql, nome  # b0 e b2 já são só até 36 meses


def test_graficos_so_em_vega_com_campos_declarados():
    for nome, spec in VEGA.items():
        w = WIDGETS[nome]
        assert w["spec"]["widgetType"] == "custom-vega-viz", nome
        campos = [f["name"] for f in w["queries"][0]["query"]["fields"]]
        assert campos == [f["fieldName"] for f in w["spec"]["encodings"]["fields"]], nome
        texto = json.dumps(spec)
        lidos = {n["field"] for n in nos(spec) if isinstance(n.get("field"), str)}
        lidos |= set(re.findall(r"datum\.(\w+)", texto)) | set(re.findall(r"data\('databricks_query'\)\[0\]\.(\w+)", texto))
        criados = {"label", "value"}  # do eixo
        for n in nos(spec):  # o que as transformações criam não vem da consulta
            como = n.get("as", [])
            criados |= set(como if isinstance(como, list) else [como])
        assert lidos - criados <= set(campos), (nome, lidos - set(campos))


def test_letra_grande_sem_legenda():
    for nome, spec in VEGA.items():
        for n in nos(spec):
            assert n.get("legend") is None, nome
            for chave in ["fontSize", "labelFontSize", "subtitleFontSize"]:
                if isinstance(n.get(chave), int):
                    assert n[chave] >= 18, (nome, chave, n[chave])
        if "title" in spec:
            titulo = spec["config"]["title"]
            assert (titulo["anchor"], titulo["fontSize"], titulo["subtitleFontSize"]) == ("start", 26, 18), nome
    # grade e eixo de valores só no gráfico das profissões, como no desenho aprovado
    assert [n for n, s in VEGA.items() if any(x.get("grid") for x in nos(s))] == ["profissoes-barras"]
    assert "Salário mínimo" not in json.dumps(VEGA, ensure_ascii=False)


def test_cores_por_esfera():
    escalas = [n for s in VEGA.values() for n in nos(s) if n.get("domain") == list(NOVAS) and "range" in n]
    assert escalas and all(e["range"] == list(NOVAS.values()) for e in escalas)


def test_nenhum_resultado_digitado():
    assert not re.search(r"23 dos 26|3\.726|4\.422|16\.815|\+19%|\+351|quatro vezes|13 em cada|menos de 3 |"
                         r"-30%|91,80|131,50|\+216|\+14%|\+160%|\+56%|\+22%|\+8%", ESCRITO)


def test_nada_afirma_que_o_salario_e_bruto():
    # nem o dicionário nem a nota técnica dizem isso
    assert not re.search(r"\bbrut[oa]", json.dumps(PAINEL, ensure_ascii=False), re.I)


def test_widgets_nao_se_sobrepoem():
    for nome, pagina in PAGINAS.items():
        usadas = [(x, y) for p in (i["position"] for i in pagina.values())
                  for x in range(p["x"], p["x"] + p["width"]) for y in range(p["y"], p["y"] + p["height"])]
        assert len(usadas) == len(set(usadas)) and max(x for x, _ in usadas) == 11, nome


def test_resposta_com_as_alturas_pedidas():
    assert casas("Resposta") == {
        "resposta-titulo": (0, 0, 12, 3), "resposta-privado": (0, 3, 3, 4), "resposta-municipal": (3, 3, 3, 4),
        "resposta-estadual": (6, 3, 3, 4), "resposta-federal": (9, 3, 3, 4), "resposta-salario": (0, 7, 7, 9),
        "resposta-pontos": (7, 7, 5, 9), "resposta-medio": (0, 16, 7, 7), "resposta-parecida": (7, 16, 5, 7),
        "resposta-notas": (0, 23, 12, 3)}


def test_profissoes_tem_filtro_unico_comecando_em_por_hora():
    filtro = WIDGETS["profissoes-medida"]["spec"]
    assert filtro["widgetType"] == "filter-single-select"
    assert filtro["disallowAll"]  # hora e mês não dividem o mesmo eixo
    assert filtro["selection"]["defaultSelection"]["values"]["values"] == [{"value": "Por hora"}]
    dataset = WIDGETS["profissoes-medida"]["queries"][0]["query"]["datasetName"]
    filtrados = [n for n, w in WIDGETS.items() if w.get("queries") and w["queries"][0]["query"]["datasetName"] == dataset]
    assert sorted(filtrados) == ["profissoes-barras", "profissoes-medida"]  # os cartões não mudam com o filtro


def test_avisos_das_abas_antigas_continuam():
    for pagina, trechos in {
        "Resposta": ["sem_df", "datum.medio"],
        "Estados e cidades": ["linha_medio", "nota_sp", "nota_am", "cidade_medio", "prefeitura_nota",
                              "a vantagem não é maior na cidade pequena", "Sem o Distrito Federal"],
        "Profissões": ["A exceção é o engenheiro civil", "médico, dentista e professor universitário",
                       "o médico é a única profissão que perde nas duas contas",
                       "o resultado muda sem o Distrito Federal", "poucas horas", "PJ ou autônomos",
                       "carteira assinada"],
        "Demissões": ["com ou sem justa causa", "Pedido de demissão, acordo, fim de contrato e empresa encerrada",
                      "arredondados", "começou 2025 empregado"],
        "Como ler": ["PJ ou autônomos", "Depende", "de -5% a +5%", "população estimada de 2025 (IBGE)", "R$ 1.518",
                     "estatais e outros celetistas públicos", "Estabilidade, aposentadoria e FGTS",
                     "https://github.com/Ith4c4/Estudo_de_Caso---Concurso_X_CLT"],
    }.items():
        for trecho in trechos:
            assert trecho in escrito_em(pagina), (pagina, trecho)


# posições (linha, coluna) pedidas
QUADRADINHOS = {
    "RR": (0, 1), "AP": (0, 2), "AM": (1, 1), "PA": (1, 2), "MA": (1, 3), "CE": (1, 4), "RN": (1, 5),
    "AC": (2, 0), "RO": (2, 1), "TO": (2, 2), "PI": (2, 3), "PE": (2, 4), "PB": (2, 5),
    "MT": (3, 1), "GO": (3, 2), "BA": (3, 3), "SE": (3, 4), "AL": (3, 5),
    "MS": (4, 1), "SP": (4, 2), "MG": (4, 3), "ES": (4, 4), "PR": (5, 2), "RJ": (5, 3), "RS": (6, 1), "SC": (6, 2)}


def test_mapa_de_quadradinhos_26_estados_em_posicoes_unicas():
    con = duckdb.connect()
    con.execute("CREATE TABLE b1_estados (uf VARCHAR, escolaridade VARCHAR, tempo_casa VARCHAR, resultado VARCHAR, diferenca DOUBLE)")
    codigos = "11 12 13 14 15 16 17 21 22 23 24 25 26 27 28 29 31 32 33 35 41 42 43 50 51 52".split()
    situacoes = ["ganha", "depende", "salario_faltando", "perde"]
    for i, uf in enumerate(codigos):
        con.execute("INSERT INTO b1_estados VALUES (?, 'Superior completo', 'ate_36_meses', ?, ?)",
                    [uf, situacoes[i % 4], i - 5.0])
    cursor = con.execute(sql_de("estados"))
    linhas = [dict(zip([d[0] for d in cursor.description], l)) for l in cursor.fetchall()]
    assert {l["sigla"]: (l["linha"], l["coluna"]) for l in linhas} == QUADRADINHOS
    sem = [l for l in linhas if l["situacao"] == "Falta salário"]
    assert sem and all(l["texto"] == "–" for l in sem)
    assert all(l["texto"].endswith("%") for l in linhas if l["situacao"] != "Falta salário")
