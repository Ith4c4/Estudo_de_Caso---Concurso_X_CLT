"""Regras do dashboard, lidas do próprio arquivo publicado."""
import json
import re

import duckdb

from filtrar import RAIZ

PAINEL = json.loads((RAIZ / "src/dashboard/rais_concurso.lvdash.json").read_text(encoding="utf-8"))
CORES = {"Privado": "#878787", "Municipal": "#EF9F27", "Estadual": "#378ADD", "Federal": "#1D9E75"}
PAGINAS = {p["displayName"]: {i["widget"]["name"]: i for i in p["layout"]} for p in PAINEL["pages"]}
WIDGETS = {n: i["widget"] for p in PAGINAS.values() for n, i in p.items()}
VEGA = {n: json.loads(w["spec"]["jsonSpec"]["spec"]) for n, w in WIDGETS.items() if "jsonSpec" in w.get("spec", {})}
TEXTO = "".join("".join(w["multilineTextboxSpec"]["lines"]) for w in WIDGETS.values() if "multilineTextboxSpec" in w)


def nos(objeto):
    """Todos os dicionários dentro de uma especificação."""
    if isinstance(objeto, dict):
        yield objeto
        for v in objeto.values():
            yield from nos(v)
    elif isinstance(objeto, list):
        for v in objeto:
            yield from nos(v)


def filtro(nome):
    return WIDGETS[nome]["queries"][0]["query"]["filters"][0]["expression"]


def test_abas_na_ordem_aprovada():
    assert list(PAGINAS) == ["Resposta", "Brasil", "Estados", "Rio: a exceção", "Rio: por que muda", "Profissões", "Por hora",
                             "Demissões", "Cidades", "Como ler"]


def test_fontes_do_tema_como_no_rascunho():
    assert PAINEL["uiSettings"]["theme"]["fontSettings"] == {
        "base": {"fontSize": 18}, "widgetTitle": {"fontSize": 24},
        "fieldTitle": {"fontSize": 18}, "fieldValue": {"fontSize": 20}}


def test_tema_claro_igual_nos_dois_modos():
    tema = PAINEL["uiSettings"]["theme"]
    for chave, cor in [("canvasBackgroundColor", "#EEF0F0"), ("widgetBackgroundColor", "#FFFFFF"),
                       ("widgetBorderColor", "#FFFFFF"), ("fontColor", "#16202E")]:
        assert tema[chave] == {"light": cor, "dark": cor}, chave
    assert tema["fontFamily"] == "Inter"


def test_toda_consulta_filtra_o_tempo_de_casa():
    for dataset in PAINEL["datasets"]:
        sql = "".join(dataset["queryLines"])
        assert "tempo_casa" in sql or "b0_brasil" in sql or "b2_profissoes" in sql, dataset["name"]  # b0 e b2 já são só até 36 meses


def test_graficos_so_em_vega_com_campos_declarados():
    datasets = {d["name"] for d in PAINEL["datasets"]}
    for nome, spec in VEGA.items():
        w = WIDGETS[nome]
        assert w["spec"]["widgetType"] == "custom-vega-viz", nome
        consulta = w["queries"][0]["query"]
        assert consulta["datasetName"] in datasets
        campos = [f["name"] for f in consulta["fields"]]
        assert campos == [f["fieldName"] for f in w["spec"]["encodings"]["fields"]], nome
        lidos = {n["field"] for n in nos(spec) if isinstance(n.get("field"), str)}
        lidos |= set(re.findall(r"datum\.(\w+)", json.dumps(spec)))
        criados = {"coluna", "quanto", "label", "anos_texto", "linhas"}
        for n in nos(spec):  # o que as transformações criam não vem da consulta
            como = n.get("as", [])
            criados |= set(como if isinstance(como, list) else [como])
        assert lidos - criados <= set(campos), (nome, lidos - set(campos))


def test_sem_legenda_grade_eixo_de_valores_nem_fonte_pequena():
    for nome, spec in VEGA.items():
        menor = 15 if nome in PAGINAS["Resposta"] else 16  # o visual aprovado usa 15 nas legendas pequenas
        for n in nos(spec):
            assert n.get("legend") is None and not n.get("grid"), nome
            assert n.get("fontSize", 16) >= menor and n.get("labelFontSize", 16) >= menor, nome
            if n.get("type") == "quantitative" and "scale" in n:
                assert n["axis"] is None, nome
    assert "Salário mínimo" not in json.dumps(VEGA, ensure_ascii=False)


def test_colunas_de_salario_iguais_nos_dois_niveis():
    for nome, escolaridade in [("salario-superior", "Superior completo")]:
        spec = VEGA[nome]
        assert filtro(nome) == f"`escolaridade` = '{escolaridade}'"
        assert spec["encoding"]["x"]["sort"] == list(CORES)
        assert spec["encoding"]["x"]["axis"] is None
        cor = spec["encoding"]["color"]["scale"]
        assert dict(zip(cor["domain"], cor["range"])) == CORES
        textos = [c for c in spec["layer"] if c["mark"]["type"] == "text"]
        assert [c["encoding"]["text"]["field"] for c in textos] == ["valor_texto", "quem", "dif_texto"]
        assert [c["mark"]["fontSize"] for c in textos] == [24, 20, 26]


def test_topo_e_destaques():
    pergunta, resposta, linha = [(c["mark"], c["encoding"]["text"]["value"]) for c in VEGA["topo"]["layer"]]
    assert pergunta[1] == "No Rio, o servidor municipal novo com faculdade"
    assert (pergunta[0]["fontSize"], pergunta[0]["color"]) == (32, "#EF9F27")
    assert (resposta[1], resposta[0]["fontSize"]) == ("ganha quase o mesmo que o privado", 32)
    assert linha[1] == "Rio de Janeiro, 2025. Salário de quem tem superior e entrou há até 3 anos"
    assert "entram" not in json.dumps(VEGA, ensure_ascii=False)
    for nome, escolaridade in [("destaque-superior", "Superior completo")]:
        assert WIDGETS[nome]["queries"][0]["query"]["datasetName"] == "destaque"
        assert filtro(nome) == f"`escolaridade` = '{escolaridade}'"
        numero = VEGA[nome]["layer"][0]
        assert numero["encoding"]["text"]["field"] == "parte_municipal"
        assert (numero["mark"]["color"], numero["mark"]["fontSize"]) == ("#EF9F27", 60)
    # nenhum resultado digitado à mão nos widgets
    assert not re.search(r"261|72%|66%|84%|3\.652", json.dumps(VEGA, ensure_ascii=False) + TEXTO)


def test_por_que_muda():
    pagina = PAGINAS["Rio: por que muda"]
    assert VEGA["compara"]["title"]["text"] == "A vantagem encolhe quando se compara gente parecida"
    assert VEGA["tempo"]["title"]["text"] == "Anos no mesmo emprego"
    assert " ".join(VEGA["compara"]["title"]["subtitle"]) == (
        "Rio de Janeiro, 2025. Quanto o servidor ganha a mais que o privado. "
        "Superior completo a partir da segunda barra")
    assert " ".join(VEGA["tempo"]["title"]["subtitle"]) == (
        "Rio de Janeiro, 2025. Metade está há mais tempo que isso, metade há menos")
    for nome in ["compara", "tempo"]:
        titulo = VEGA[nome]["title"]
        assert (titulo["anchor"], titulo["color"], titulo["fontSize"]) == ("middle", "#EF9F27", 30)
        assert titulo["frame"] == "bounds"
    assert VEGA["compara"]["layer"][1]["encoding"]["text"]["format"] == "+.0%"  # +160%, +56%, +22%
    assert filtro("compara") == "`nivel` = 'Superior completo'"
    assert "E até 3 anos de casa" in VEGA["compara"]["encoding"]["y"]["axis"]["labelExpr"]
    a, b = pagina["compara"]["position"], pagina["tempo"]["position"]
    assert b["y"] > a["y"] + a["height"]  # espaço entre os blocos


def test_profissoes_avisa_no_topo_sobre_as_horas():
    topo = json.dumps(VEGA["profissoes-topo"], ensure_ascii=False)
    for trecho in ["Salário do mês. No privado, muito professor universitário",
                   "tem contrato de poucas horas: veja a aba Por hora."]:
        assert trecho in topo, trecho


def test_como_ler_em_duas_colunas_com_fonte_no_fim():
    pagina = PAGINAS["Como ler"]
    esquerda, direita = pagina["como-ler"]["position"], pagina["limitacoes"]["position"]
    assert (esquerda["x"], direita["x"], esquerda["width"], direita["width"]) == (0, 6, 6, 6)
    assert WIDGETS["contagens"]["queries"][0]["query"]["datasetName"] == "contagens"
    for trecho in ["Mediana", "Vínculo", "Até 3 anos", "R$ 1.518", "estatais e outros celetistas públicos",
                   "Estabilidade, aposentadoria e FGTS", "RAIS 2025, Ministério do Trabalho e Emprego",
                   "https://github.com/Ith4c4/rais-concurso"]:
        assert trecho in TEXTO, trecho
    assert max(i["position"]["y"] for i in pagina.values()) == pagina["rodape"]["position"]["y"]


def test_nada_afirma_que_o_salario_e_bruto():
    # nem o dicionário nem a nota técnica dizem isso
    assert not re.search(r"\bbrut[oa]", json.dumps(PAINEL, ensure_ascii=False), re.I)


def test_widgets_nao_se_sobrepoem():
    for pagina in PAGINAS.values():
        casas = [(x, y) for p in (i["position"] for i in pagina.values())
                 for x in range(p["x"], p["x"] + p["width"]) for y in range(p["y"], p["y"] + p["height"])]
        assert len(casas) == len(set(casas)) and max(x for x, _ in casas) == 11


def test_paginas_de_salario_cabem_sem_rolar():
    # cada linha da grade tem cerca de 40 px; a tela útil, cerca de 700
    for nome in ["Rio: a exceção"]:
        assert max(p["y"] + p["height"] for p in (i["position"] for i in PAGINAS[nome].values())) * 40 <= 700, nome


def test_rio_mostra_a_comparacao_por_cidade_e_idade_sem_apagar_a_direta():
    # +8% é a diferença por lugar e idade (b1_estados, RJ, superior até 36); o -2% segue no gráfico, vindo da consulta
    textos = [c["encoding"]["text"].get("value") for c in VEGA["destaque-superior"]["layer"]]
    assert "Comparando cidades e idades parecidas, o municipal passa a +8%." in textos
    assert max(i["position"]["y"] + i["position"]["height"] for i in PAGINAS["Rio: a exceção"].values()) * 40 <= 700


def textos_vega(nome):
    return json.dumps(VEGA[nome], ensure_ascii=False)


def test_brasil_faculdade_primeiro_e_medio_embaixo():
    pagina = PAGINAS["Brasil"]
    topo, superior, medio = (pagina[n]["position"] for n in ["brasil-topo", "brasil-superior", "brasil-medio"])
    assert all(p["width"] == 12 and p["x"] == 0 for p in (superior, medio))  # nunca lado a lado
    assert topo["y"] < superior["y"] < medio["y"] and superior["height"] >= medio["height"]
    nota = pagina["brasil-nota-superior"]["position"]
    assert (nota["y"] + nota["height"]) * 40 <= 700  # a parte de faculdade cabe sem rolar
    for trecho in ["Passar em concurso é ficar bem de vida?",
                   "No salário, sim: o servidor novo ganha mais que o privado nas três esferas.",
                   "de cada 100 estão no federal, que paga muito mais.",
                   "Brasil, 2025. Quem tem faculdade e até 3 anos de casa"]:
        assert trecho in textos_vega("brasil-topo"), trecho
    assert filtro("brasil-superior") == "`escolaridade` = 'Superior completo'"
    assert filtro("brasil-medio") == "`escolaridade` = 'Médio completo'"
    for nome in ["brasil-superior", "brasil-medio"]:
        cor = VEGA[nome]["encoding"]["color"]["scale"]
        assert dict(zip(cor["domain"], cor["range"])) == CORES
        textos = [c["encoding"]["text"]["field"] for c in VEGA[nome]["layer"] if c["mark"]["type"] == "text"]
        assert textos == ["valor_texto", "quem", "dif_texto", "novos_texto"]
    # a mesma régua: cada real vale os mesmos pixels nos dois gráficos, e o de médio é mais baixo
    def pixels_por_real(nome, sobra):
        baixo, alto = VEGA[nome]["layer"][0]["encoding"]["y"]["scale"]["domain"]
        return (pagina[nome]["position"]["height"] * 40 - sobra) / (alto - baixo)

    assert abs(pixels_por_real("brasil-medio", 60) / pixels_por_real("brasil-superior", 10) - 1) < 0.05
    assert medio["height"] < superior["height"]
    assert not re.search(r"13 de cada|404\.850|351|16\.815", json.dumps(VEGA, ensure_ascii=False))


# posições (linha, coluna) pedidas
QUADRADINHOS = {
    "RR": (0, 1), "AP": (0, 2), "AM": (1, 1), "PA": (1, 2), "MA": (1, 3), "CE": (1, 4), "RN": (1, 5),
    "AC": (2, 0), "RO": (2, 1), "TO": (2, 2), "PI": (2, 3), "PE": (2, 4), "PB": (2, 5),
    "MT": (3, 1), "GO": (3, 2), "BA": (3, 3), "SE": (3, 4), "AL": (3, 5),
    "MS": (4, 1), "SP": (4, 2), "MG": (4, 3), "ES": (4, 4), "PR": (5, 2), "RJ": (5, 3), "RS": (6, 1), "SC": (6, 2)}


def sql_de(nome):
    return "".join(next(d for d in PAINEL["datasets"] if d["name"] == nome)["queryLines"])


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
    assert len({(l["linha"], l["coluna"]) for l in linhas}) == len(linhas) == 26
    sem = [l for l in linhas if l["situacao"] == "Falta salário"]
    assert sem and all(l["texto"] == "–" for l in sem)
    assert all(l["texto"].endswith("%") for l in linhas if l["situacao"] != "Falta salário")


def test_estados_quatro_numeros_e_quadradinhos():
    numeros = [c for c in VEGA["estados-numeros"]["layer"] if c["mark"]["fontSize"] >= 60]
    assert [c["encoding"]["text"]["field"] for c in numeros] == ["ganha", "perde", "depende", "falta"]
    assert [c["mark"]["color"] for c in numeros] == ["#AFA9EC", "#D55E00", "#E8ECF0", "#AEB7C2"]
    assert "0 empata" not in textos_vega("estados-numeros")
    assert "choropleth" not in json.dumps(PAINEL)
    mapa = PAGINAS["Estados"]["estados-mapa"]["position"]
    assert mapa["width"] < 12 and mapa["x"] == (12 - mapa["width"]) / 2 and mapa["height"] * 40 / 7 >= 80
    retangulo, sigla, numero = VEGA["estados-mapa"]["layer"]
    fundo = retangulo["encoding"]["fill"]["scale"]
    assert dict(zip(fundo["domain"], fundo["range"])) == {
        "Ganha": "#AFA9EC", "Depende": "transparent", "Falta salário": "#444C55", "Perde": "#D55E00"}
    letra = sigla["encoding"]["color"]["scale"]
    assert dict(zip(letra["domain"], letra["range"]))["Ganha"] == "#26215C"
    assert (sigla["encoding"]["text"]["field"], numero["encoding"]["text"]["field"]) == ("sigla", "texto")
    assert numero["mark"]["fontWeight"] == "bold" and numero["mark"]["fontSize"] > sigla["mark"]["fontSize"] >= 18


def test_barras_das_paginas_novas_com_letra_grande_e_altura_por_barra():
    for nome, barras in [("profissoes-barras", 17), ("hora-barras", 17), ("demissoes-barras", 5),
                         ("cidades-superior", 8), ("cidades-medio", 8), ("prefeitura-barras", 4)]:
        spec = VEGA[nome]
        assert spec["encoding"]["y"]["axis"]["labelFontSize"] >= 20 and spec["encoding"]["y"]["axis"]["labelLimit"] >= 320, nome
        assert spec["encoding"]["x"]["axis"] is None
        assert all(c["mark"]["fontSize"] >= 20 for c in spec["layer"] if c["mark"]["type"] == "text"), nome
        pagina = next(p for p in PAGINAS.values() if nome in p)
        assert pagina[nome]["position"]["height"] >= barras, nome  # ao menos 40 px por barra
    assert filtro("profissoes-barras") == "`medida` = 'mensal'" and filtro("hora-barras") == "`medida` = 'hora'"


def test_textos_aprovados_das_paginas_novas():
    for nome, trechos in {
        "profissoes-topo": ["Por mês, o servidor ganha mais que o privado", "profissões"],
        "profissoes-notas": ["A exceção é o engenheiro civil", "deixam de ganhar"],
        "hora-topo": ["Por hora contratada, o médico servidor", "ganha menos que o privado"],
        "hora-notas": ["Muitos médicos do setor privado trabalham como PJ ou autônomos e não aparecem na RAIS.",
                       "A comparação é só com o médico de carteira assinada."],
        "demissoes-topo": ["De cada 100 servidores novos", "foram mandados embora"],
        "demissoes-notas": ["com ou sem justa causa"],
        "cidades-topo": ["Em cidades de todos os tamanhos,", "a prefeitura paga mais que o privado"],
        "cidades-nota": ["A vantagem não é maior na cidade pequena."],
        "prefeitura-topo": ["mais de um terço do emprego formal"],
    }.items():
        for trecho in trechos:
            assert trecho in textos_vega(nome), (nome, trecho)
    for trecho in ["PJ ou autônomos", "Depende", "de -5% a +5%", "população estimada de 2025 (IBGE)"]:
        assert trecho in TEXTO, trecho


NOVAS = {"Privado": "#a3abb5", "Municipal": "#7fb2e5", "Estadual": "#2f74c0", "Federal": "#0c3b7a"}


def test_resposta_na_grade_do_desenho_aprovado():
    casas = {n: (i["position"]["x"], i["position"]["width"]) for n, i in PAGINAS["Resposta"].items()}
    assert casas == {"resposta-titulo": (0, 12), "resposta-privado": (0, 3), "resposta-municipal": (3, 3),
                     "resposta-estadual": (6, 3), "resposta-federal": (9, 3), "resposta-salario": (0, 7),
                     "resposta-pontos": (7, 5), "resposta-medio": (0, 7), "resposta-parecida": (7, 5)}


def test_resposta_le_tudo_da_gold():
    assert "b0_brasil" in sql_de("resposta")
    nomes = [n for n in PAGINAS["Resposta"] if n != "resposta-titulo"]
    for nome in nomes:
        assert WIDGETS[nome]["queries"][0]["query"]["datasetName"] == "resposta", nome
    escrito = json.dumps([VEGA[n] for n in nomes], ensure_ascii=False)
    escrito += "".join(WIDGETS["resposta-titulo"]["multilineTextboxSpec"]["lines"])
    assert not re.search(r"3\.726|4\.422|7\.639|16\.815|2\.096|6\.078|\+19%|\+105|\+351|\+331|quatro vezes|13 em cada",
                         escrito)


def test_resposta_cores_e_titulos_a_esquerda():
    for nome in ["resposta-salario", "resposta-pontos", "resposta-medio", "resposta-parecida"]:
        spec = VEGA[nome]
        assert spec["config"]["title"]["anchor"] == "start" and spec["title"]["subtitle"], nome
        escalas = [n for n in nos(spec) if n.get("domain") == list(NOVAS) and "range" in n]
        assert escalas and all(e["range"] == list(NOVAS.values()) for e in escalas), nome
