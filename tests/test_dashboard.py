"""Regras do dashboard, lidas do próprio arquivo publicado."""
import json
import re

from filtrar import RAIZ

PAINEL = json.loads((RAIZ / "src/dashboard/rais_concurso.lvdash.json").read_text(encoding="utf-8"))
WIDGETS = [item["widget"] for item in PAINEL["pages"][0]["layout"]]
GRAFICOS = {w["name"]: w for w in WIDGETS if "spec" in w}
TEXTO = "".join("".join(w["multilineTextboxSpec"]["lines"]) for w in WIDGETS if "multilineTextboxSpec" in w)
CORES = {"Privado": "#878787", "Municipal": "#EF9F27", "Estadual": "#378ADD", "Federal": "#1D9E75"}
BARRAS = {n: w for n, w in GRAFICOS.items() if w["spec"]["widgetType"] == "bar"}


def test_toda_consulta_filtra_o_tempo_de_casa():
    for dataset in PAINEL["datasets"]:
        assert "tempo_casa" in "".join(dataset["queryLines"]), dataset["name"]


def test_campos_dos_graficos_existem_na_consulta():
    for nome, w in BARRAS.items():
        campos = {f["name"] for f in w["queries"][0]["query"]["fields"]}
        e = w["spec"]["encodings"]
        usados = {e[k]["fieldName"] for k in ("x", "y", "color") if k in e} | {x["fieldName"] for x in e.get("extra", [])}
        assert usados <= campos, nome


def test_cores_fixas_por_grupo_e_vantagem_em_lilas():
    for nome in ["salario-superior", "salario-medio", "tempo"]:
        cor = BARRAS[nome]["spec"]["encodings"]["color"]
        assert cor["fieldName"] == "quem", nome
        assert {m["value"]: m["color"] for m in cor["scale"]["mappings"]} == CORES, nome
    # sem cor por categoria, a barra usa a primeira cor do tema
    assert PAINEL["uiSettings"]["theme"]["visualizationColors"][0] == "#AFA9EC"
    assert all("color" not in BARRAS[n]["spec"]["encodings"] for n in ["compara-superior", "compara-medio"])


def test_tema_escuro_igual_nos_dois_modos():
    tema = PAINEL["uiSettings"]["theme"]
    for chave, cor in [("canvasBackgroundColor", "#10161D"), ("widgetBackgroundColor", "#1B2530"),
                       ("widgetBorderColor", "#2F3D4B"), ("fontColor", "#E8ECF0")]:
        assert tema[chave] == {"light": cor, "dark": cor}, chave


def test_salario_minimo_so_nos_graficos_de_salario_e_na_mesma_escala():
    com_linha = {n: w for n, w in GRAFICOS.items() if w["spec"].get("annotations")}
    assert set(com_linha) == {"salario-superior", "salario-medio"}
    for w in com_linha.values():
        linha = w["spec"]["annotations"][0]["encodings"]
        assert linha["y"]["dataValue"] == "1518"
        assert linha["label"]["value"] == "Salário mínimo 2025: R$ 1.518"
    assert len({json.dumps(w["spec"]["encodings"]["y"]["scale"]) for w in com_linha.values()}) == 1


def test_topo_centralizado_em_laranja():
    spec = GRAFICOS["topo"]["spec"]
    vega = json.loads(spec["jsonSpec"]["spec"])
    marcas = [c["mark"] for c in vega["layer"]]
    assert [c["encoding"]["text"]["value"] for c in vega["layer"]] == [
        "Passar em concurso é ficar bem de vida?", "Depende de qual concurso."]
    assert all(m["align"] == "center" for m in marcas) and marcas[0]["color"] == "#EF9F27"


def test_quatro_numeros_lidos_da_gold_com_a_base_escrita():
    nomes = ["num-municipal", "num-estadual", "num-federal", "num-parte"]
    for nome, campo, titulo in zip(nomes, ["municipal", "estadual", "federal", "parte_municipal"],
                                   ["Municipal x privado", "Estadual x privado", "Federal x privado",
                                    "Novos servidores que são municipais"]):
        w = GRAFICOS[nome]
        assert w["queries"][0]["query"]["datasetName"] == "destaque"
        assert w["spec"]["encodings"]["value"]["fieldName"] == campo
        assert w["spec"]["frame"]["title"] == titulo
    assert "Superior completo, até 3 anos no emprego" in TEXTO
    # nenhum número digitado à mão no topo
    assert not re.search(r"261|72%", TEXTO + GRAFICOS["topo"]["spec"]["jsonSpec"]["spec"])


def test_limitacoes_rodape_e_nome_da_pagina():
    for trecho in ["estatais e outros celetistas públicos", "Estabilidade, aposentadoria e FGTS",
                   "RAIS 2025, Ministério do Trabalho e Emprego", "Rio de Janeiro",
                   "https://github.com/Ith4c4/rais-concurso"]:
        assert trecho in TEXTO, trecho
    assert [p["displayName"] for p in PAINEL["pages"]] == ["Rio de Janeiro"]


def test_nada_afirma_que_o_salario_e_bruto():
    # nem o dicionário nem a nota técnica dizem isso
    assert not re.search(r"\bbrut[oa]", json.dumps(PAINEL, ensure_ascii=False), re.I)


def posicao(nome):
    return next(i["position"] for i in PAINEL["pages"][0]["layout"] if i["widget"]["name"] == nome)


def test_numeros_em_portugues_e_sem_abreviar():
    assert PAINEL["uiSettings"]["locale"] == "pt-BR"
    for nome in ["salario-superior", "salario-medio"]:
        formato = GRAFICOS[nome]["spec"]["encodings"]["y"]["format"]
        assert (formato["type"], formato["currencyCode"], formato["abbreviation"]) == ("number-currency", "BRL", "none")
        assert formato["decimalPlaces"] == {"type": "exact", "places": 0}


def test_tempo_de_emprego_com_uma_casa():
    # arredondado na consulta: o rótulo da barra ignora o formato
    sql = "".join(next(d for d in PAINEL["datasets"] if d["name"] == "tempo")["queryLines"])
    assert "ROUND(tempo_meses / 12, 1) AS anos" in sql
    e = GRAFICOS["tempo"]["spec"]["encodings"]
    assert (e["x"]["fieldName"], e["y"]["fieldName"]) == ("anos", "rotulo")  # barras horizontais
    formato = e["x"]["format"]
    assert formato == {"type": "number-plain", "decimalPlaces": {"type": "exact", "places": 1}}


def test_graficos_de_diferenca_lado_a_lado_na_mesma_escala_com_rotulos_curtos():
    a, b = posicao("compara-superior"), posicao("compara-medio")
    assert (a["y"], a["width"], b["width"], b["x"]) == (b["y"], 6, 6, 6)
    eixos = [GRAFICOS[n]["spec"]["encodings"] for n in ["compara-superior", "compara-medio"]]
    assert eixos[0]["y"]["scale"] == eixos[1]["y"]["scale"] and "domain" in eixos[0]["y"]["scale"]
    for e in eixos:
        assert e["x"]["scale"]["sort"]["orderedValues"] == ["Todo mundo", "Mesma escolaridade", "Até 36 meses"]
    for n in ["compara-superior", "compara-medio"]:
        assert "545.128 x 3.547.678" in GRAFICOS[n]["spec"]["frame"]["description"]


def test_salarios_lado_a_lado_com_rotulos_curtos():
    a, b = posicao("salario-superior"), posicao("salario-medio")
    assert (a["y"], a["width"], b["width"], b["x"]) == (b["y"], 6, 6, 6)
    for nome in ["salario-superior", "salario-medio"]:
        e = GRAFICOS[nome]["spec"]["encodings"]
        assert e["x"]["fieldName"] == "quem"
        assert e["x"]["scale"]["sort"]["orderedValues"] == list(CORES)
        # os avisos de poucos dados e salário faltando continuam na dica da barra
        assert "rotulo" in [x["fieldName"] for x in e["extra"]]


def test_grade_sem_buracos():
    faixas = {}
    for i in PAINEL["pages"][0]["layout"]:
        p = i["position"]
        faixas.setdefault((p["y"], p["height"]), []).append(p["width"])
    y = 0
    for (topo, altura), larguras in sorted(faixas.items()):
        assert (topo, sum(larguras)) == (y, 12)
        y += altura
