"""Regras do dashboard, lidas do próprio arquivo publicado."""
import json
import re

from filtrar import RAIZ

PAINEL = json.loads((RAIZ / "src/dashboard/rais_concurso.lvdash.json").read_text(encoding="utf-8"))
WIDGETS = [item["widget"] for item in PAINEL["pages"][0]["layout"]]
GRAFICOS = {w["name"]: w for w in WIDGETS if "spec" in w}
TEXTO = "".join("".join(w["multilineTextboxSpec"]["lines"]) for w in WIDGETS if "multilineTextboxSpec" in w)
CINZA = "#9CA3AF"


def test_toda_consulta_filtra_o_tempo_de_casa():
    for dataset in PAINEL["datasets"]:
        assert "tempo_casa" in "".join(dataset["queryLines"]), dataset["name"]


def test_campos_dos_graficos_existem_na_consulta():
    for nome, w in GRAFICOS.items():
        campos = {f["name"] for f in w["queries"][0]["query"]["fields"]}
        e = w["spec"]["encodings"]
        usados = {e[k]["fieldName"] for k in ("x", "y", "color") if k in e} | {x["fieldName"] for x in e.get("extra", [])}
        assert usados <= campos, nome


def test_privado_cinza_e_servidor_na_cor_de_destaque():
    destaque = PAINEL["uiSettings"]["theme"]["visualizationColors"][0]
    for nome, w in GRAFICOS.items():
        cor = w["spec"]["encodings"].get("color")
        if cor:
            mapa = {m["value"]: m["color"] for m in cor["scale"]["mappings"]}
            assert mapa == {"Privado": CINZA, "Servidor": destaque}, nome
    # sem cor por categoria, a barra usa a primeira cor do tema, a do servidor
    assert destaque != CINZA


def test_salario_minimo_so_nos_graficos_de_salario_e_na_mesma_escala():
    com_linha = {n: w for n, w in GRAFICOS.items() if w["spec"].get("annotations")}
    assert set(com_linha) == {"salario-superior", "salario-medio"}
    for w in com_linha.values():
        linha = w["spec"]["annotations"][0]["encodings"]
        assert linha["y"]["dataValue"] == "1518"
        assert linha["label"]["value"] == "Salário mínimo 2025: R$ 1.518"
    assert len({json.dumps(w["spec"]["encodings"]["y"]["scale"]) for w in com_linha.values()}) == 1


def test_topo_limitacoes_e_rodape():
    for trecho in ["Passar em concurso é ficar bem de vida?", "261% a mais", "72% a mais", "2% a menos", "66%",
                   "estatais e outros celetistas públicos", "Estabilidade, aposentadoria e FGTS",
                   "RAIS 2025, Ministério do Trabalho e Emprego", "Rio de Janeiro",
                   "https://github.com/Ith4c4/rais-concurso"]:
        assert trecho in TEXTO, trecho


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
    formato = GRAFICOS["tempo"]["spec"]["encodings"]["y"]["format"]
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


def test_resposta_em_letra_maior_e_caixas_na_altura_do_texto():
    linhas = next(w for w in WIDGETS if w["name"] == "resposta")["multilineTextboxSpec"]["lines"]
    assert linhas[0] == "## Depende de qual concurso.\n" and linhas[-1].startswith("### ")
    assert [posicao(n)["height"] for n in ["pergunta", "resposta", "limitacoes", "rodape"]] == [2, 3, 6, 1]
    # sem buracos nem sobreposição: cada faixa começa onde a anterior termina
    y = 0
    for topo, altura in sorted({(i["position"]["y"], i["position"]["height"]) for i in PAINEL["pages"][0]["layout"]}):
        assert topo == y
        y += altura
