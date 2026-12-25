"""Regras do dashboard, lidas do próprio arquivo publicado."""
import json
import re

from filtrar import RAIZ

PAINEL = json.loads((RAIZ / "src/dashboard/rais_concurso.lvdash.json").read_text(encoding="utf-8"))
CORES = {"Privado": "#878787", "Municipal": "#EF9F27", "Estadual": "#378ADD", "Federal": "#1D9E75"}
PAGINAS = {p["displayName"]: {i["widget"]["name"]: i for i in p["layout"]} for p in PAINEL["pages"]}
WIDGETS = {n: i["widget"] for p in PAGINAS.values() for n, i in p.items()}
VEGA = {n: json.loads(w["spec"]["jsonSpec"]["spec"]) for n, w in WIDGETS.items() if "spec" in w}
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


def test_quatro_paginas():
    assert list(PAGINAS) == ["A resposta", "Nível médio", "Por que muda", "Como ler"]


def test_fontes_do_tema_como_no_rascunho():
    assert PAINEL["uiSettings"]["theme"]["fontSettings"] == {
        "base": {"fontSize": 18}, "widgetTitle": {"fontSize": 24},
        "fieldTitle": {"fontSize": 18}, "fieldValue": {"fontSize": 20}}


def test_tema_escuro_igual_nos_dois_modos():
    tema = PAINEL["uiSettings"]["theme"]
    for chave, cor in [("canvasBackgroundColor", "#10161D"), ("widgetBackgroundColor", "#1B2530"),
                       ("widgetBorderColor", "#2F3D4B"), ("fontColor", "#E8ECF0")]:
        assert tema[chave] == {"light": cor, "dark": cor}, chave


def test_toda_consulta_filtra_o_tempo_de_casa():
    for dataset in PAINEL["datasets"]:
        assert "tempo_casa" in "".join(dataset["queryLines"]), dataset["name"]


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
        criados = {"coluna", "quanto", "label", "anos_texto"}
        assert lidos - criados <= set(campos), (nome, lidos - set(campos))


def test_sem_legenda_grade_eixo_de_valores_nem_fonte_pequena():
    for nome, spec in VEGA.items():
        for n in nos(spec):
            assert n.get("legend") is None and not n.get("grid"), nome
            assert n.get("fontSize", 16) >= 16 and n.get("labelFontSize", 16) >= 16, nome
            if n.get("type") == "quantitative" and "scale" in n:
                assert n["axis"] is None, nome
    assert "Salário mínimo" not in json.dumps(VEGA, ensure_ascii=False)


def test_colunas_de_salario_iguais_nos_dois_niveis():
    for nome, escolaridade in [("salario-superior", "Superior completo"), ("salario-medio", "Médio completo")]:
        spec = VEGA[nome]
        assert filtro(nome) == f"`escolaridade` = '{escolaridade}'"
        assert spec["encoding"]["x"]["sort"] == list(CORES)
        assert spec["encoding"]["x"]["axis"] is None
        cor = spec["encoding"]["color"]["scale"]
        assert dict(zip(cor["domain"], cor["range"])) == CORES
        textos = [c for c in spec["layer"] if c["mark"]["type"] == "text"]
        assert [c["encoding"]["text"]["field"] for c in textos] == ["valor_texto", "quem", "dif_texto"]
        assert [c["mark"]["fontSize"] for c in textos] == [24, 20, 26]
    a, b = (VEGA[n]["layer"][0]["encoding"]["y"]["scale"] for n in ["salario-superior", "salario-medio"])
    assert a == b


def test_topo_e_destaques():
    pergunta, resposta, linha = [(c["mark"], c["encoding"]["text"]["value"]) for c in VEGA["topo"]["layer"]]
    assert pergunta[1] == "Passar em concurso é ficar bem de vida?"
    assert (pergunta[0]["fontSize"], pergunta[0]["color"]) == (44, "#EF9F27")
    assert (resposta[1], resposta[0]["fontSize"]) == ("Depende de qual concurso.", 28)
    assert linha[1] == "Rio de Janeiro, 2025. Salário de quem tem superior e entrou há até 3 anos"
    assert [c["encoding"]["text"]["value"] for c in VEGA["topo-medio"]["layer"]] == [
        "No nível médio, o servidor ganha mais nas três esferas", "Rio de Janeiro, 2025. Quem entrou há até 3 anos"]
    for nome, escolaridade in [("destaque-superior", "Superior completo"), ("destaque-medio", "Médio completo")]:
        assert WIDGETS[nome]["queries"][0]["query"]["datasetName"] == "destaque"
        assert filtro(nome) == f"`escolaridade` = '{escolaridade}'"
        numero = VEGA[nome]["layer"][0]
        assert numero["encoding"]["text"]["field"] == "parte_municipal"
        assert (numero["mark"]["color"], numero["mark"]["fontSize"]) == ("#EF9F27", 60)
    # nenhum resultado digitado à mão nos widgets
    assert not re.search(r"261|72%|66%|84%|3\.652", json.dumps(VEGA, ensure_ascii=False) + TEXTO)


def test_por_que_muda():
    pagina = PAGINAS["Por que muda"]
    assert VEGA["compara"]["title"]["text"] == "A vantagem encolhe quando se compara gente parecida"
    assert VEGA["tempo"]["title"]["text"] == "Anos no mesmo emprego"
    assert VEGA["compara"]["title"]["subtitle"] == (
        "Quanto o servidor ganha a mais que o privado. Superior completo a partir da segunda barra")
    assert VEGA["tempo"]["title"]["subtitle"] == "Metade está há mais tempo que isso, metade há menos"
    assert filtro("compara") == "`nivel` = 'Superior completo'"
    assert "E até 3 anos de casa" in VEGA["compara"]["encoding"]["y"]["axis"]["labelExpr"]
    a, b = pagina["compara"]["position"], pagina["tempo"]["position"]
    assert b["y"] > a["y"] + a["height"]  # espaço entre os blocos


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
    for nome in ["A resposta", "Nível médio"]:
        assert max(p["y"] + p["height"] for p in (i["position"] for i in PAGINAS[nome].values())) * 40 <= 700, nome


def test_rio_mostra_a_comparacao_por_tamanho_de_cidade_sem_apagar_a_direta():
    # +12% é a diferença ajustada da fase B (b1_estados, RJ, superior até 36); o -2% segue no gráfico, vindo da consulta
    textos = [c["encoding"]["text"].get("value") for c in VEGA["destaque-superior"]["layer"]]
    assert "Comparando cidades de tamanho parecido, o municipal passa a +12%." in textos
    assert "Comparando cidades" not in json.dumps(VEGA["destaque-medio"], ensure_ascii=False)
    assert max(i["position"]["y"] + i["position"]["height"] for i in PAGINAS["A resposta"].values()) * 40 <= 700
