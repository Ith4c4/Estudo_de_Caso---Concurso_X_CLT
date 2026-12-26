"""Bônus: confere a PNAD com o IBGE, calcula medianas e margens de erro e grava docs/analises/bonus-pnad.md.

A margem vem dos 200 pesos de replicação do IBGE, que ficam só no PC. Sai com erro se um total não bater.
"""
import sys

import numpy as np

import pnad

SAIDA = pnad.RAIZ / "docs/analises/bonus-pnad.md"
# mil pessoas e coeficiente de variação (%), out-nov-dez de 2025. SIDRA 4097; a divisão por CNPJ é da 6320
OFICIAL = {
    "Total de ocupados": ([], 102_998, 0.2),
    "Privado com carteira": (["01"], 39_409, 0.5),
    "Privado sem carteira": (["02"], 13_565, 0.9),
    "Doméstico com carteira": (["03"], 1_371, 2.8),
    "Doméstico sem carteira": (["04"], 4_199, 1.4),
    "Público com carteira": (["05"], 1_619, 2.4),
    "Público sem carteira": (["06"], 3_383, 1.7),
    "Militar e estatutário": (["07"], 8_002, 1.2),
    "Empregador": (["08"], 4_152, 2.1),
    "Conta própria": (["09"], 26_109, 0.6),
    "Conta própria com CNPJ": ("1", 7_143, 1.4),
    "Conta própria sem CNPJ": ("2", 18_966, 0.8),
    "Familiar auxiliar": (["10"], 1_190, 2.6),
}
NIVEIS = ["Total", "Médio completo", "Superior completo"]
MEDIDAS = {"renda": 0, "horas": 0, "hora": 2}  # casas decimais
COMPARACOES = [("Servidor estatutário", "Conta própria com CNPJ", "Médio completo"),
               ("Servidor estatutário", "Conta própria com CNPJ", "Superior completo"),
               ("Sem carteira privado", "CLT privado", "Superior completo")]


def medianas(valores: np.ndarray, pesos: np.ndarray) -> np.ndarray:
    """Uma mediana por coluna de pesos: o menor valor que acumula pelo menos metade do peso."""
    ordem = np.argsort(valores, kind="stable")
    acumulado = np.cumsum(pesos[ordem], axis=0)
    return valores[ordem][(acumulado >= acumulado[-1] / 2).argmax(axis=0)]


def erro_padrao(estimativa: float, replicas: np.ndarray) -> float:
    return float(np.sqrt(((replicas - estimativa) ** 2).sum() / (len(replicas) - 1)))


def diferenca(a: dict, b: dict) -> dict:
    """Mediana de a menos a de b. A margem usa a diferença em cada réplica, então conta o que as duas têm em comum."""
    valor = a["mediana"] - b["mediana"]
    margem = 1.96 * erro_padrao(valor, a["replicas"] - b["replicas"])
    return {"valor": valor, "margem": margem, "cabe": bool(abs(valor) <= margem)}


def confianca(cv: float, n: int) -> str:
    if cv > 30 or n < 50:
        return "não confiável"
    return "confiável" if cv <= 15 and n >= 100 else "cautela"


def br(valor: float, casas: int = 0) -> str:
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def tabela_md(cabecalho: list[str], linhas: list[list[str]], textos: int = 1) -> str:
    regua = ["---"] * textos + ["---:"] * (len(cabecalho) - textos)
    return "\n".join("| " + " | ".join(l) + " |" for l in [cabecalho, regua, *linhas])


def conferir_oficial(d: dict[str, np.ndarray]) -> str:
    linhas, ruins = [], []
    for nome, (codigo, oficial, cv_oficial) in OFICIAL.items():
        if isinstance(codigo, str):
            filtro = (d["VD4009"] == "09") & (d["V4019"] == codigo)
        else:
            filtro = np.isin(d["VD4009"], codigo) if codigo else np.ones(len(d["V1028"]), bool)
        total = d["V1028"][filtro].sum()
        cv = 100 * erro_padrao(total, d["replicas"][filtro].sum(axis=0)) / total
        # meia unidade é o arredondamento da tabela oficial; o CV oficial tem uma casa
        if abs(total / 1000 - oficial) > 0.5 or abs(cv - cv_oficial) > 0.06:
            ruins.append(nome)
        linhas.append([nome, br(total / 1000, 1), br(oficial), br(cv, 2) + "%",
                       br(cv_oficial, 1) + "%"])
    if ruins:
        raise SystemExit(f"Não bate com o IBGE: {', '.join(ruins)}")
    return tabela_md(["Posição", "Mil pessoas, aqui", "Mil pessoas, IBGE", "CV, aqui", "CV, IBGE"], linhas)


def calcular(d: dict[str, np.ndarray]) -> list[dict]:
    """As 15 combinações de grupo e escolaridade, com as três medianas, a margem e a mediana com o peso inteiro."""
    grupo, hora = pnad.categoria(d), pnad.renda_hora(d)
    inteiro = np.rint(d["V1028"])
    celulas = []
    for g in pnad.GRUPOS:
        for nivel in NIVEIS:
            filtro = grupo == g
            if nivel != "Total":
                filtro &= np.array([pnad.ESCOLARIDADE.get(e) == nivel for e in d["VD3004"]])
            pessoas = d["V1028"][filtro].sum()
            celula = {"grupo": g, "nivel": nivel, "n": int(filtro.sum()), "pessoas": pessoas,
                      "pessoas_inteiro": int(inteiro[filtro].sum()),
                      "sem_renda": 100 * d["V1028"][filtro & np.isnan(d["VD4016"])].sum() / pessoas}
            for medida, valores in (("renda", d["VD4016"]), ("horas", d["V4039"]), ("hora", hora)):
                k = filtro & ~np.isnan(valores)
                v = valores[k]
                mediana = medianas(v, d["V1028"][k][:, None])[0]
                replicas = medianas(v, d["replicas"][k])
                erro = erro_padrao(mediana, replicas)
                cv = 100 * erro / mediana
                celula[medida] = {"mediana": mediana, "replicas": replicas, "margem": 1.96 * erro, "cv": cv,
                                  "confianca": confianca(cv, int(k.sum())),
                                  "inteiro": medianas(v, inteiro[k][:, None])[0]}
            celulas.append(celula)
    return celulas


def relatorio(d: dict[str, np.ndarray]) -> str:
    conferencia, celulas = conferir_oficial(d), calcular(d)
    grupo, peso = pnad.categoria(d), d["V1028"]
    fora = [[c, br((grupo == c).sum()), br(peso[grupo == c].sum() / 1000, 1)] for c in pnad.FORA]
    dentro = np.isin(grupo, pnad.GRUPOS)
    fora.append(["**Total fora**", br((~dentro).sum()), br(peso[~dentro].sum() / 1000, 1)])

    def medida(c, m):
        x, casas = c[m], MEDIDAS[m]
        # a margem das horas ganha uma casa: arredondada, 2,8 viraria 3
        margem = f" ± {br(x['margem'], 1 if m == 'horas' else casas)}" if x["margem"] else "*"
        return br(x["mediana"], casas) + margem

    resultados = [[c["grupo"], c["nivel"], br(c["n"]), br(c["pessoas"] / 1000, 1), br(c["pessoas_inteiro"]),
                   br(c["sem_renda"], 2) + "%", *(medida(c, m) for m in MEDIDAS)] for c in celulas]
    por_celula = {(c["grupo"], c["nivel"]): c for c in celulas}
    diferencas = []
    for a, b, nivel in COMPARACOES:
        for m, nome in (("renda", "por mês"), ("hora", "por hora")):
            x = diferenca(por_celula[a, nivel][m], por_celula[b, nivel][m])
            diferencas.append([f"{a} menos {b}", nivel, nome, br(x["valor"], MEDIDAS[m]), br(x["margem"], MEDIDAS[m]),
                               "sim" if x["cabe"] else "não"])
    todas = [(c, m) for c in celulas for m in MEDIDAS]
    reprovadas = [f"{c['grupo']}, {c['nivel']}, {m}" for c, m in todas if c[m]["confianca"] != "confiável"]
    mudam = [f"{c['grupo']}, {c['nivel']}, {m}: {c[m]['mediana']} e {c[m]['inteiro']}"
             for c, m in todas if c[m]["mediana"] != c[m]["inteiro"]]
    situacao = "Nenhuma das 45 medianas foi reprovada." if not reprovadas else "Fora do critério: " + "; ".join(reprovadas) + "."
    peso_inteiro = ("As 45 medianas são as mesmas com o peso original e com o inteiro." if not mudam
                    else "Mudam com o peso inteiro: " + "; ".join(mudam) + ".")
    zeros = sum(c[m]["margem"] == 0 for c, m in todas)
    maior_cv = max(c[m]["cv"] for c, m in todas)
    return TEXTO.format(
        conferencia=conferencia, fora=tabela_md(["Categoria", "Entrevistados", "Mil pessoas"], fora),
        n=br(dentro.sum()), pessoas=br(peso[dentro].sum() / 1000, 1),
        resultados=tabela_md(["Grupo", "Escolaridade", "Entrevistados", "Mil pessoas", "Soma do peso inteiro",
                              "Sem renda", "Renda por mês (R$)", "Horas por semana", "Renda por hora (R$)"], resultados, 2),
        diferencas=tabela_md(["Diferença", "Escolaridade", "Renda", "Valor (R$)", "Margem (R$)", "Cabe na margem"],
                             diferencas, 3),
        situacao=situacao, peso_inteiro=peso_inteiro, zeros=zeros, maior_cv=br(maior_cv, 1))


TEXTO = """\
# Bônus: a PNAD Contínua serve para comparar quem trabalha sem carteira ou por conta própria?

Gerado por `src/bonus/margens.py`. Dados do 4º trimestre de 2025, em reais do próprio trimestre.

**Serve.** As 15 combinações de grupo e escolaridade têm amostra e precisão suficientes em renda, horas e renda por hora. As horas valem mais como contexto: a mediana é sempre 40 ou 44.

## Variáveis

Nomes e códigos do dicionário oficial. Tudo se refere ao trabalho principal.

| O quê | Variável | Códigos |
|---|---|---|
| Ocupado | VD4002 | 1 ocupado, 2 desocupado |
| Posição na ocupação | V4012 | 1 doméstico, 2 militar, 3 setor privado, 4 setor público, 5 empregador, 6 conta própria, 7 familiar não remunerado |
| Posição e carteira juntas | VD4009 | 01 privado com carteira, 02 privado sem, 03 doméstico com, 04 doméstico sem, 05 público com, 06 público sem, 07 militar e estatutário, 08 empregador, 09 conta própria, 10 familiar auxiliar |
| Carteira assinada | V4029 | 1 sim, 2 não |
| Servidor estatutário | V4028 | 1 sim, 2 não |
| Esfera | V4014 | 1 federal, 2 estadual, 3 municipal |
| CNPJ | V4019 | 1 sim, 2 não |
| Escolaridade | VD3004 | 5 médio completo, 7 superior completo; os outros códigos viram Outros |
| Horas habituais por semana | V4039 | 1 a 120 |
| Rendimento habitual por mês | VD4016 | em reais |
| Estado | UF | 27 códigos do IBGE |
| Peso | V1028 | calibrado |
| Pesos de replicação | V1028001 a V1028200 | |

Os grupos: **Servidor estatutário** é V4012 = 4 e V4028 = 1, o que já deixa o militar de fora. **CLT privado** é VD4009 = 01 e **Sem carteira privado** é 02. **Conta própria** é VD4009 = 09, separada pelo CNPJ em V4019.

## Conferência com o IBGE

{conferencia}

CV é o coeficiente de variação: a margem de erro em relação ao tamanho do número. As pessoas e os CVs batem no arredondamento. A divisão por CNPJ vem da tabela 6320 do SIDRA; o resto, da 4097.

## Quem fica de fora

{fora}

Os cinco grupos somam {n} entrevistados e {pessoas} mil pessoas. Cada ocupado cai em uma só categoria.

## Resultados

Medianas ponderadas, com margem de erro de 95%. O asterisco marca margem zero.

{resultados}

"Total" junta todas as escolaridades do grupo, inclusive as que na tabela do Databricks aparecem como Outros. "Soma do peso inteiro" é o que a coluna `peso` da tabela soma. {peso_inteiro}

## Diferença entre os grupos

{diferencas}

A diferença é recalculada com cada um dos 200 pesos de replicação, e a margem, de 95%, sai dela, não da soma das margens de cada grupo. Quando a diferença cabe na margem, os dados não mostram quem ganha mais; isso não prova que os dois ganham igual.

## Como ler

- **0% sem renda não quer dizer que todos responderam.** O IBGE imputa o rendimento de quem não respondeu, e o arquivo não marca quais valores são imputados. A não resposta não pode ser medida aqui.
- **Os sem renda** recebem só benefícios ou não recebem nada. Na tabela a renda deles é vazia, não zero.
- **Margem zero não é valor exato.** Em {zeros} das 45 medianas, os 200 pesos de replicação deram o mesmo número, quase sempre redondo. A margem não cobre erro nem arredondamento de quem responde.
- **Horas andam em degraus.** Uma margem em horas vem de a mediana trocar de um valor redondo para outro, não de um intervalo contínuo.
- **Renda por hora** é a renda do mês dividida por (horas por semana × 52 / 12), a mesma conta usada com a RAIS.

## Margem de erro e critério

A mediana é recalculada com cada um dos 200 pesos de replicação. O erro padrão é a raiz da soma dos quadrados das distâncias até a estimativa, dividida por 199, e a margem é 1,96 vez isso. A fórmula não aparece nas notas técnicas consultadas; ela foi validada por reproduzir os CVs que o IBGE publica: os da tabela acima e, conferidos à parte, os da renda média de quatro posições (tabela 5439).

| Situação | Critério |
|---|---|
| Confiável | CV até 15% e pelo menos 100 entrevistados |
| Não confiável | CV acima de 30% ou menos de 50 entrevistados |
| Cautela | o que fica no meio |

Os cortes são escolha deste estudo, fixados antes de ver os resultados; não são regra do IBGE. {situacao} O maior CV foi {maior_cv}%.

## Limites na comparação com a RAIS

- A PNAD conta pessoas, pelo trabalho principal. A RAIS conta vínculos.
- Na PNAD a renda é declarada pelo morador. Na RAIS é informada pelo empregador.
- As horas da PNAD são as habituais. As da RAIS são as contratadas.
- Aqui é um trimestre. A RAIS cobre o ano.
- Superior completo inclui mestrado e doutorado, que a RAIS separa. Entre os servidores estatutários desse nível, até 12,6% têm ou cursam um deles.
- Não há corte por tempo no trabalho, que a comparação principal com a RAIS usa.

## Fontes

- [Microdados e dicionário da PNAD Contínua](https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados/)
- SIDRA, tabelas [4097](https://sidra.ibge.gov.br/tabela/4097), [5439](https://sidra.ibge.gov.br/tabela/5439) e [6320](https://sidra.ibge.gov.br/tabela/6320)
- [Notas técnicas da PNAD Contínua](https://biblioteca.ibge.gov.br/visualizacao/livros/liv102172_notas_tecnicas.pdf) e [nota sobre os pesos de replicação](https://biblioteca.ibge.gov.br/visualizacao/livros/liv101866.pdf)
"""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    SAIDA.write_text(relatorio(pnad.ler(replicas=True)), encoding="utf-8", newline="\n")
    print(f"gravado {SAIDA.relative_to(pnad.RAIZ)}")


if __name__ == "__main__":
    main()
