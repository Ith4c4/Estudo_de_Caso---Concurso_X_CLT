"""Duas análises no PC: idade e tempo de emprego; horas e ocupações de mestres e doutores.

Os nomes das ocupações vêm do dicionário oficial, salvo em dados/dicionario/layout.xlsx.
"""
import html
import re
import sys
import zipfile

import duckdb

import silver_local
from filtrar import RAIZ
from resultados import PRIVADO, SERVIDOR, br, diferenca, marcas, tabela

FAIXA_IDADE = """CASE WHEN idade < 30 THEN 'até 29' WHEN idade < 40 THEN '30 a 39'
    WHEN idade < 50 THEN '40 a 49' WHEN idade >= 50 THEN '50 ou mais' END"""
FAIXA_HORAS = """CASE WHEN coalesce(horas, 0) <= 0 THEN '0. zero ou vazio' WHEN horas < 10 THEN '1. menos de 10'
    WHEN horas < 20 THEN '2. 10 a 19' WHEN horas < 30 THEN '3. 20 a 29' WHEN horas < 40 THEN '4. 30 a 39'
    WHEN horas <= 44 THEN '5. 40 a 44' ELSE '6. mais de 44' END"""
NOVATO = "até 36 meses no emprego"
RECORTES = ["até 29", "30 a 39", "40 a 49", "50 ou mais", NOVATO]
ESFERAS = ["todas", "municipal", "estadual", "federal"]
NIVEIS = ["Mestrado", "Doutorado"]
GRUPOS = [(SERVIDOR, "Servidor"), (PRIVADO, "Privado")]
MEDIDAS = """count(*) AS vinculos, count(salario) AS com_salario,
    100.0 * count(*) FILTER (WHERE salario IS NULL) / count(*) AS pct_sem, median(salario) AS salario,
    median(salario_hora) AS hora, median(horas) AS horas, median(idade) AS idade"""
# escrita depois de ver os números de 2025; rever se os dados mudarem
LEITURA = """## Leitura do teste: professores com poucas horas
**A hipótese se confirma** como explicação do sinal contrário entre salário mensal e por hora.

- No privado, professores são 46% dos mestres e 64% dos doutores, e mais de 96% de quem tem menos de 10 horas.
- Essas faixas curtas têm salário por hora muito alto (R$ 207 no mestrado, R$ 261 no doutorado).
- Só com 30 horas ou mais, o doutorado passa de -1% para +31% por hora. No mestrado, hora (-9%) e mês (-16%) passam a ter o mesmo sinal.
- No mestrado com 30 horas ou mais, o servidor ganha mais entre professores (+43% por hora) e quase igual entre não professores (-1%). O total fica negativo porque os dois grupos têm proporções muito diferentes de professores.

**Ressalva:** há ocupações com mediana de 1 hora semanal e cerca de R$ 5 mil por mês (CBO 234510). A hora contratada provavelmente não reflete o trabalho nesses casos; é hipótese. A comparação mensal também muda quando se olha só quem tem 30 horas ou mais.
"""
PLANILHA_OCUPACAO = "xl/worksheets/sheet5.xml"  # planilha "ocupação" do dicionário


def ler_ocupacoes() -> dict[str, str]:
    with zipfile.ZipFile(RAIZ / "dados/dicionario/layout.xlsx") as z:
        textos = z.read("xl/sharedStrings.xml").decode("utf-8")
        planilha = z.read(PLANILHA_OCUPACAO).decode("utf-8")
    textos = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", si)))
              for si in re.findall(r"<si>(.*?)</si>", textos, re.S)]
    celulas = (textos[int(i)] for i in re.findall(r't="s"[^>]*><v>(\d+)</v>', planilha))
    return dict(t.split(":", 1) for t in celulas if re.match(r"\d{6}:", t))


def buscar(con, sql: str) -> list[dict]:
    cursor = con.execute(sql)
    nomes = [d[0] for d in cursor.description]
    return [dict(zip(nomes, l)) for l in cursor.fetchall()]


def pct(valor) -> str:
    return br(valor, 1) + "%"


def lado(r: dict) -> tuple:
    return r["com_salario"], r["pct_sem"]


def comparacao(nome: list[str], s: dict, p: dict) -> list[str]:
    return [*nome, br(s["vinculos"]), br(p["vinculos"]), pct(s["pct_sem"]), pct(p["pct_sem"]),
            br(s["salario"]), br(p["salario"]), diferenca(s["salario"], p["salario"])[1],
            br(s["hora"], 2), br(p["hora"], 2), diferenca(s["hora"], p["hora"])[1], marcas(lado(s), lado(p))]


CABECALHO = ["Vínc. serv.", "Vínc. priv.", "Sem sal. serv.", "Sem sal. priv.", "Mensal serv.", "Mensal priv.",
             "Dif. %", "Hora serv.", "Hora priv.", "Dif. %", "Marca"]


def idade_e_tempo(con) -> str:
    linhas = buscar(con, f"""
        SELECT escolaridade, recorte, grupo, CASE WHEN GROUPING(esfera) = 1 THEN 'todas' ELSE esfera END AS esfera, {MEDIDAS}
        FROM (SELECT *, {FAIXA_IDADE} AS recorte FROM base
              UNION ALL SELECT *, '{NOVATO}' FROM base WHERE tempo_meses <= 36)
        WHERE escolaridade IN ('Médio completo', 'Superior completo') AND recorte IS NOT NULL
        GROUP BY GROUPING SETS ((escolaridade, recorte, grupo, esfera), (escolaridade, recorte, grupo))""")
    r = {(l["escolaridade"], l["recorte"], l["grupo"], l["esfera"]): l for l in linhas}
    partes = []
    for escolaridade in ["Médio completo", "Superior completo"]:
        corpo = []
        for recorte in RECORTES:
            p = r[escolaridade, recorte, PRIVADO, "todas"]
            for esfera in ESFERAS:
                s = r.get((escolaridade, recorte, SERVIDOR, esfera))
                if s:
                    corpo.append(comparacao([recorte, esfera], s, p) + [br(s["idade"]), br(p["idade"])])
        partes.append(f"### {escolaridade}\n" + tabela(["Recorte", "Esfera", *CABECALHO, "Idade serv.", "Idade priv."], corpo))
    return "\n\n".join(partes)


def pos_graduacao(con, ocupacoes: dict[str, str]) -> str:
    con.register("nomes", __import__("pyarrow").table({"cbo": list(ocupacoes), "nome": list(ocupacoes.values())}))
    con.execute("""CREATE TEMP TABLE pos AS
        SELECT b.*, lpad(trim(b.cbo), 6, '0') AS codigo, coalesce(n.nome, '(sem nome no dicionário)') AS ocupacao,
               coalesce(n.nome LIKE 'Professor%', false) AS professor
        FROM base b LEFT JOIN nomes n ON n.cbo = lpad(trim(b.cbo), 6, '0')
        WHERE escolaridade IN ('Mestrado', 'Doutorado')""")
    partes = []
    for nivel in NIVEIS:
        horas = []
        for grupo, nome in GRUPOS:
            for l in buscar(con, f"""SELECT {FAIXA_HORAS} AS faixa, {MEDIDAS},
                    100.0 * count(*) / sum(count(*)) OVER () AS parte,
                    100.0 * count(*) FILTER (WHERE professor) / count(*) AS pct_prof
                    FROM pos WHERE escolaridade = '{nivel}' AND grupo = '{grupo}' GROUP BY 1 ORDER BY 1"""):
                horas.append([nome, l["faixa"][3:], br(l["vinculos"]), pct(l["parte"]), pct(l["pct_prof"]),
                              br(l["salario"]), br(l["hora"], 2), marcas(lado(l))])
        ocup = buscar(con, f"""SELECT codigo, ocupacao, {MEDIDAS}, 100.0 * count(*) / sum(count(*)) OVER () AS parte
            FROM pos WHERE escolaridade = '{nivel}' AND grupo = '{PRIVADO}'
            GROUP BY 1, 2 ORDER BY vinculos DESC LIMIT 10""")
        ocup = [[l["codigo"], l["ocupacao"], br(l["vinculos"]), pct(l["parte"]), br(l["horas"]), br(l["salario"]),
                 br(l["hora"], 2), marcas(lado(l))] for l in ocup]

        teste = []
        for rotulo, filtro in [("todos", "true"), ("só professores", "professor"), ("sem professores", "NOT professor"),
                               ("30 horas ou mais", "horas >= 30"), ("menos de 30 horas", "horas < 30"),
                               ("professores, 30 h ou mais", "professor AND horas >= 30"),
                               ("não professores, 30 h ou mais", "NOT professor AND horas >= 30")]:
            r = {l["grupo"]: l for l in buscar(con, f"""SELECT grupo, {MEDIDAS} FROM pos
                WHERE escolaridade = '{nivel}' AND {filtro} GROUP BY 1""")}
            s, p = r[SERVIDOR], r[PRIVADO]
            teste.append([rotulo, br(s["vinculos"]), br(p["vinculos"]), br(s["horas"]), br(p["horas"]),
                          br(s["salario"]), br(p["salario"]), diferenca(s["salario"], p["salario"])[1],
                          br(s["hora"], 2), br(p["hora"], 2), diferenca(s["hora"], p["hora"])[1],
                          marcas(lado(s), lado(p))])
        partes.append(f"""### {nivel}
#### Horas contratadas
{tabela(["Grupo", "Horas", "Vínculos", "Parte do grupo", "Professores na faixa", "Mensal", "Por hora", "Marca"], horas)}

#### Dez ocupações mais comuns no privado
{tabela(["CBO", "Ocupação", "Vínculos", "Parte", "Horas medianas", "Mensal", "Por hora", "Marca"], ocup)}

#### Teste
{tabela(["Recorte", "Vínc. serv.", "Vínc. priv.", "Horas serv.", "Horas priv.", "Mensal serv.", "Mensal priv.", "Dif. %", "Hora serv.", "Hora priv.", "Dif. %", "Marca"], teste)}""")
    return "\n\n".join(partes)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    con = duckdb.connect()
    silver_local.criar_visoes(con, (RAIZ / "dados/parquet/completo/ano=2025/vinculos.parquet").as_posix())
    con.execute(f"""CREATE TEMP TABLE base AS SELECT grupo, esfera, escolaridade, cbo, idade, horas, tempo_meses,
        salario, salario_hora FROM silver WHERE grupo IN ('{SERVIDOR}', '{PRIVADO}')""")
    texto = f"""# Idade, tempo de emprego e pós-graduação (RAIS 2025, RJ)

Gerado no PC por `src/ingestao/analises_extras.py`. Vínculos ativos em 31/12 e não abandonados; servidor sem os cedidos. Salários são medianas em R$; a diferença é servidor menos privado, sobre o privado. O privado não tem esfera: cada esfera é comparada com o mesmo privado. Marcas: "poucos dados" abaixo de 100 vínculos com salário; "muito salário faltando" acima de 20% sem salário.

## 1. Idade e tempo de emprego
"{NOVATO}" é o mais perto que a base chega de "acabou de passar".

{idade_e_tempo(con)}

## 2. Mestrado e doutorado
"Professor" é a ocupação cujo nome no dicionário da RAIS começa com "Professor". A hora é a contratada, semanal.

{pos_graduacao(con, ler_ocupacoes())}

{LEITURA}"""
    (RAIZ / "docs/analises/idade-tempo-e-pos.md").write_text(texto, encoding="utf-8", newline="\n")
    print(texto)


if __name__ == "__main__":
    main()
