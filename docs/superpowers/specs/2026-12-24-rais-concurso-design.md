# Desenho: "Passar em concurso é ficar bem de vida?"

## Objetivo
Aprender Databricks na prática e ter um projeto de portfólio, respondendo se o servidor ganha mais e está há mais tempo no emprego atual que o celetista privado de mesma escolaridade.

## Fora do escopo
- Provar causa (que o concurso é o que aumenta o salário).
- Calcular retorno do tempo de estudo ou considerar quem não passou.
- Streaming, machine learning e app próprio.

## Restrições
- Databricks Free Edition: só serverless, com cota, e internet de saída restrita. A coleta roda no PC.
- Databricks CLI com o perfil `free` (o mesmo workspace serve a outros projetos).
- Repositório no GitHub (Ith4c4), sem arquivos de dados. Começa privado.

## Abordagens consideradas
| Abordagem | Ganha | Perde |
|---|---|---|
| RAIS, só RJ, um ano | Rápido de fechar | Sem Brasil e sem evolução |
| RAIS, Brasil, vários anos | Volume e história | Risco de estourar a cota |
| RAIS + PNAD | Inclui informais | Duas bases, mais trabalho |

**Escolhida:** as três em sequência (A → B → C). A fase A é construída com ano e UF como parâmetros, para a B ser carga de mais dados. Cada fase termina publicável. Só a A é planejada agora.

## Como a fase A funciona
1. **Coleta (local, Python):** baixar o arquivo da RAIS que contém o RJ, filtrar apenas UF e colunas, gravar Parquet. As colunas incluem idade ou faixa etária: não é usada na fase A, evita refazer a coleta.
2. **Envio:** copiar o Parquet para um volume do Unity Catalog pelo Databricks CLI.
3. **Pipeline (Lakeflow Spark Declarative Pipelines):** bronze (como chegou), silver (tipos, códigos traduzidos, grupos definidos no CONTEXT.md, filtros de vínculo ativo em 31/12 e não abandonado, com a contagem do que saiu em cada um, e separação do servidor efetivo), gold (mediana de salário mensal, de salário por hora contratada e de tempo de emprego por grupo, esfera e escolaridade, com contagem de vínculos).
4. **Qualidade:** regras no pipeline para código desconhecido, salário zerado ou vazio e campo obrigatório vazio, com contagem. Salário zerado ou vazio não descarta a linha: ela só fica fora das medianas de salário.
5. **Dashboard AI/BI:** resposta principal no topo, recortes por esfera e escolaridade, limitações visíveis.
6. **Versionamento:** pipeline e dashboard descritos em Declarative Automation Bundle no repositório.

## Critérios de pronto da fase A
- Do arquivo baixado ao dashboard seguindo só o README.
- Contagem de vínculos do RJ conferida contra um número oficial do mesmo ano.
- As três perguntas do README respondidas, com o n de cada grupo.

## Decisões (aprovadas em 2026-12-24)
- **Servidor:** só estatutário efetivo (tipos 30 e 31) em órgão público. Comissionados e temporários à parte.
- **Militares:** CBO do grupo 0 e categoria 307 ou 314, em grupo próprio. CBO do grupo 0 sem essas categorias é `militar_nao_confirmado`: contado e fora das comparações (decisão de 2026-12-24, depois da conferência).
- **Cedidos:** efetivo com categoria 410 é `servidor_cedido`, contado e fora das comparações (possível contagem dupla, hipótese).
- **Intermitentes:** seguem no celetista privado.
- **Avisos:** a gold leva o percentual sem salário; o dashboard marca "muito salário faltando" acima de 20% e "poucos dados" abaixo de 100 com salário.
- **Estatais:** celetista em 2011 ou 2038 é celetista público.
- **Esfera:** pela natureza jurídica (CONCLA 2021). 1198, 1210 e 1228 são "não classificado".
- **Salário faltando:** medir no PC antes de gastar cota; parar se passar de 20% entre os efetivos de alguma esfera.
- **Conferência:** ativos em 31/12 não abandonados no RJ = 4.871.282.
- **Categoria do trabalhador:** usada para confirmar os militares (307 e 314), separar os cedidos (410) e descrever os vínculos.
- **Vínculos:** ativos em 31/12 e não abandonados. O tempo de emprego é medido até essa data.
- **Jornada:** salário mensal como principal, mais uma visão por hora contratada.
- **Salário:** média do ano.
- **Condição de parada:** se o dicionário oficial não permitir separar efetivos, comissionados e militares, ou não tiver a média do ano, parar e apresentar as opções.

## A confirmar no plano
- Ano: 2025 é o mais recente publicado (a palavra "definitivo" não foi encontrada).
- Nomes reais das colunas no arquivo (o dicionário já foi conferido).
- Tamanho do recorte do RJ e consumo de cota.
