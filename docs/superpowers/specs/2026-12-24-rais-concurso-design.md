# Desenho: "Passar em concurso é ficar bem de vida?"

## Objetivo
Aprender Databricks na prática e ter um projeto de portfólio, respondendo se o servidor ganha mais e fica mais tempo no emprego que o celetista privado de mesma escolaridade.

## Fora do escopo
- Provar causa (que o concurso é o que aumenta o salário).
- Calcular retorno do tempo de estudo ou considerar quem não passou.
- Streaming, machine learning e app próprio.

## Restrições
- Databricks Free Edition: só serverless, com cota, e internet de saída restrita. A coleta roda no PC.
- Repositório no GitHub (Ith4c4), sem arquivos de dados. Começa privado.

## Abordagens consideradas
| Abordagem | Ganha | Perde |
|---|---|---|
| RAIS, só RJ, um ano | Rápido de fechar | Sem Brasil e sem evolução |
| RAIS, Brasil, vários anos | Volume e história | Risco de estourar a cota |
| RAIS + PNAD | Inclui informais | Duas bases, mais trabalho |

**Escolhida:** as três em sequência (A → B → C). A fase A é construída com ano e UF como parâmetros, para a B ser carga de mais dados. Cada fase termina publicável. Só a A é planejada agora.

## Como a fase A funciona
1. **Coleta (local, Python):** baixar o arquivo da RAIS que contém o RJ, filtrar UF e colunas necessárias, gravar Parquet.
2. **Envio:** copiar o Parquet para um volume do Unity Catalog pelo Databricks CLI.
3. **Pipeline (Lakeflow Spark Declarative Pipelines):** bronze (como chegou), silver (tipos, códigos traduzidos, grupos definidos no CONTEXT.md), gold (mediana de salário e de tempo de emprego por grupo, esfera e escolaridade, com contagem de vínculos).
4. **Qualidade:** regras no pipeline para código desconhecido, salário zerado ou negativo e campo obrigatório vazio, com contagem do que foi descartado.
5. **Dashboard AI/BI:** resposta principal no topo, recortes por esfera e escolaridade, limitações visíveis.
6. **Versionamento:** pipeline e dashboard descritos em Declarative Automation Bundle no repositório.

## Critérios de pronto da fase A
- Do arquivo baixado ao dashboard seguindo só o README.
- Contagem de vínculos do RJ conferida contra um número oficial do mesmo ano.
- As três perguntas do README respondidas, com o n de cada grupo.

## A confirmar no plano
- Último ano disponível e definitivo da RAIS (indício de 2025, ainda não conferido na fonte).
- Nomes de colunas e códigos (o formato mudou a partir de 2023).
- Tamanho do recorte do RJ e consumo de cota.
