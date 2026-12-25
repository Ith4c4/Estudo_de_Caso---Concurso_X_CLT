# Desenho da fase B: Brasil

Status: **proposta, aguardando aprovação.** Continua o desenho de 2026-12-24. Tudo o que foi decidido na fase A vale aqui, salvo o que este documento muda.

## Objetivo
Levar o estudo do RJ para o Brasil inteiro (RAIS 2025) e responder a quatro perguntas novas. Aprender modelo estrela e carga de volume maior no Databricks.

## Perguntas
| # | Pergunta | Fase |
|---|---|---|
| B1 | O concurso municipal só empata no Rio, ou no Brasil todo? | B |
| B2 | Em quais profissões o concurso compensa, e em quais não? | B |
| B3 | Quanto vale a estabilidade? | B |
| B4 | Em cidade pequena, a prefeitura é o melhor emprego? | B |
| C1 | E contra o informal e o autônomo? | C |
| C2 | O servidor está entre os quantos por cento que mais ganham no Brasil? | C |

## Fora do escopo da fase B
- Outros anos (evolução no tempo) e recortes de sexo e raça.
- Causa: continua sendo diferença entre grupos.
- PNAD Contínua: terá desenho próprio na fase C.

## Como cada pergunta será respondida

### B1. Municipal por estado
- Servidor municipal x celetista privado **do mesmo estado**, com a mesma escolaridade (médio e superior completo).
- Dois recortes: todos e até 36 meses no emprego. O segundo é o principal.
- Entrega: em quantos estados o municipal ganha, empata ou perde. **Empate** = diferença entre -5% e +5%.
- Estado com mais de 20% de salário faltando em um dos lados aparece marcado e fica fora da contagem.

### B2. Profissões
- Profissão pela CBO, no nível de família (4 primeiros dígitos).
- **Lista fechada antes de olhar os resultados**, para não escolher só os casos que chamam atenção: professor da educação básica, professor universitário, enfermeiro, técnico de enfermagem, médico, dentista, psicólogo, assistente social, advogado, contador, engenheiro civil, analista de TI, técnico de TI, assistente administrativo, motorista.
- Salário mensal **e** por hora: em saúde e ensino a jornada muda muito entre os dois lados.
- Mínimo de 100 vínculos com salário em cada lado.
- Limite conhecido: muito servidor é registrado com ocupação genérica de administração, então parte da profissão real fica escondida. Medir quantos são.

### B3. Estabilidade
- População: quem **começou 2025 empregado** (não admitido no ano). Não se usa só o estoque de 31/12, porque quem foi demitido já não está nele.
- Medida: de cada 100 que começaram o ano, quantos saíram, por motivo.
- **Cuidado com os nomes do dicionário:** o código **11** ("Demissão sem Justa Causa") é iniciativa do **empregador**. O código **21** ("Desligamento sem Justa Causa") é iniciativa do **empregado** ou exoneração a pedido. Trocar os dois inverte a resposta.

| Grupo de motivo | Códigos |
|---|---|
| Mandado embora sem justa causa | 11 |
| Mandado embora com justa causa | 10 |
| Pediu para sair | 20, 21 |
| Acordo | 90 |
| Fim de contrato | 12 |
| Não é perda de emprego (transferência, posse em outro cargo, redistribuição, cessão, mudança de regime) | 22, 30 a 34, 40 |
| Aposentadoria, reforma ou morte | 50, 60 a 65, 70 a 80 |

- Comparar também dentro da mesma escolaridade e só entre contratos por prazo indeterminado.
- A mesma pessoa pode ser demitida e recontratada no ano: a medida conta vínculos.

### B4. Tamanho da cidade
- Fonte nova: população estimada de 2025 por município (IBGE).
- Faixas: até 20 mil, 20 a 100 mil, 100 a 500 mil, acima de 500 mil habitantes.
- Em cada faixa: (a) salário do servidor municipal x celetista privado, com a mesma escolaridade; (b) quanto do emprego formal da cidade está na prefeitura, com efetivos, comissionados e temporários separados.
- "Melhor emprego" aqui quer dizer maior salário mediano. A estabilidade vem da B3.

## Abordagens consideradas
| Abordagem | Ganha | Perde |
|---|---|---|
| 1. Aumentar a `gold.indicadores` com mais colunas | Reaproveita tudo | Combinações demais (estado x profissão x cidade x escolaridade x esfera), quase todas vazias |
| 2. Só modelo estrela, com o painel calculando na hora | Qualquer recorte | Mediana sobre dezenas de milhões de linhas a cada clique, gastando cota |
| 3. **Estrela + uma tabela pronta por pergunta** | Modelo flexível e painel leve | Mais tabelas para manter |

**Recomendada: 3.** O painel lê só as tabelas prontas. A estrela serve para calculá-las e para perguntas novas.

## Modelo de dados
```
              dim_municipio (UF, região, capital, população, faixa)
                    │
dim_ocupacao ── fato_vinculos ── dim_escolaridade
                    │
              dim_grupo (grupo, esfera)
```

| Tabela (schema `gold`) | Uma linha é | Para quê |
|---|---|---|
| `fato_vinculos` | um vínculo ativo em 31/12 e não abandonado | salário e tempo (B1, B2, B4) |
| `fato_desligamentos` | uma combinação de dimensões e motivo, com a contagem | B3 |
| `dim_municipio`, `dim_ocupacao`, `dim_escolaridade`, `dim_grupo` | um item | descrever os fatos |
| `b1_estados`, `b2_profissoes`, `b3_estabilidade`, `b4_cidades` | uma linha do resultado | alimentar o painel |
| `indicadores` | como na fase A | continua existindo |

**Por que dois fatos diferentes:** contagem pode ser somada, então os desligamentos já ficam resumidos. Mediana não pode, então o salário precisa ficar por vínculo.

As dimensões são compartilhadas pelos dois fatos. As regras continuam em um só arquivo, usado no PC e no Spark.

## Coleta
- Todos os arquivos de vínculos de 2025, um por vez: baixar, testar, filtrar colunas e gravar um Parquet por UF.
- Colunas novas: motivo do desligamento, mês de admissão, mês de desligamento e tipo de admissão. Sexo e raça também são coletados, **só para não refazer a coleta** se a pergunta entrar depois.
- Tamanho, estimado pela proporção do RJ: cerca de 4 GB compactados para baixar e de 1,5 a 2,5 GB em Parquet. Confirmar no FTP antes.

## Ordem de carga, com parada em cada degrau
1. **RJ no pipeline novo.** Os 683 recortes da fase A têm que sair idênticos. Se mudar um, a fase B quebrou algo.
2. **Uma região pequena**, para ver outros estados e medir tempo e cota.
3. **Brasil inteiro**, uma execução.

Se a cota não permitir o degrau 3, a alternativa é calcular a `fato_vinculos` por região. Decidir só se acontecer.

## Conferências
- Vínculos ativos em 31/12, **por UF**, iguais à tabela oficial da RAIS 2025.
- Salário faltando por UF e esfera, medido no PC antes de gastar cota.
- PC x Databricks nas tabelas das quatro perguntas.
- Toda chave dos fatos existe na sua dimensão. O que não existir é contado em "não informado", nunca descartado em silêncio.
- Motivos de desligamento: a soma dos grupos, mais quem não foi desligado (código 00), é igual ao total de quem começou o ano.
- Militares e cedidos: repetir a conferência da fase A por UF. As regras foram decididas olhando só o RJ.

## Pontos de parada
| Condição | O que fazer |
|---|---|
| Os números do RJ mudaram | parar |
| Contagem de uma UF diferente da oficial | parar e explicar |
| Mais de 20% sem salário entre os servidores municipais em mais de 5 estados | parar: a B1 pode não se sustentar |
| Mais de 30% dos servidores municipais em ocupação genérica | parar: rever a B2 |
| Não dá para saber quem começou o ano empregado | parar: rever a B3 |

## Painel
O mesmo dashboard, com o padrão aprovado na fase A. O rascunho de cada página é aprovado em texto antes de montar.

### Padrão
- **Uma mensagem por página**, escrita no título. O número que a prova é o maior elemento da tela.
- **Letra grande** (nada abaixo de 16) e muito espaço vazio. A página cabe em cerca de 700 px sem rolar.
- **Valor acima da coluna** (ou ao lado, na barra horizontal). Nenhum texto sobre a barra.
- **Sem** legenda, linhas de grade, eixo de valores, título de eixo, subtítulo longo ou cartões de número soltos.
- **Cores fixas:** privado #878787, municipal #EF9F27, estadual #378ADD, federal #1D9E75; vantagem em #AFA9EC. Tema escuro.
- **Sem filtros:** o título afirma um resultado, e um filtro o tornaria falso. Outro recorte é outra página.
- Gráficos em Vega-Lite, com os valores lidos das tabelas prontas; nada escrito à mão.
- **Como ler**, a última aba: mediana, vínculo, recortes, contagens, limitações de todas as páginas, fontes e link.

### Páginas
| Aba | Conteúdo |
|---|---|
| A resposta, Nível médio, Por que muda | as três páginas aprovadas da fase A, sem mudança, marcadas como Rio de Janeiro |
| Estados (B1) | três números grandes (ganha, empata, perde) nas cores que o mapa usa, fazendo o papel da legenda, e o mapa por estado |
| Profissões (B2) | barras horizontais ordenadas pela diferença; mensal e por hora em páginas separadas, se as duas tiverem mensagem |
| Estabilidade (B3) | colunas por grupo: de cada 100, quantos foram mandados embora |
| Cidades (B4) | as quatro faixas de população, servidor municipal x privado; a parte da prefeitura no emprego em outra página |
| Como ler | uma só, para as fases A e B |

- **Mapa:** os 27 nomes de estado estão na [tabela do Databricks](https://assets.docs.databricks.com/_extras/documents/state-province-names.csv), na coluna `name`, com acento. O DF não tem município e fica sem cor na B1. A testar: se o mapa nativo deixa esconder a legenda; se não, 26 barras.
- **Genie:** desligado no começo. As tabelas têm totais e recortes que se sobrepõem, e uma pergunta livre pode somar o que não se soma. Experimento opcional no fim, só sobre as tabelas b1 a b4, com 10 perguntas de resposta conhecida.
- Os gráficos continuam no bundle. A tela pode servir de rascunho, mas o que vale é o que está no repositório.

Ideias de páginas, filtros, mapa e Genie: vídeo "DASHBOARDS no Databricks AI BI em 2026", canal A Beleza dos Dados (https://www.youtube.com/watch?v=jSYfP_a04II).

## Critérios de pronto da fase B
- As quatro perguntas respondidas no README, com o número de vínculos de cada recorte.
- Todas as conferências acima passando.
- Do download ao painel seguindo só o README.

## Fase C, só o rumo
PNAD Contínua anual de 2025, do IBGE. É pesquisa por **amostra**: exige os pesos e margem de erro, e só se compara com a RAIS em resultados agregados. C1 inclui sem carteira e conta própria. C2 localiza a mediana do servidor na distribuição de rendimento do país. A confirmar: se a pesquisa separa estatutário de militar.

## Antes de começar
1. Colocar a imagem do painel no README e marcar a fase A como versão `v1.0`.
2. Aprovar este desenho.

O e-mail no histórico e "o que eu aprendi" ficam para antes de tornar o repositório público. Não impedem a fase B.

## Escolhas propostas, para confirmar
- Só 2025.
- Empate entre -5% e +5%.
- As quatro faixas de população.
- A lista de 15 profissões.
- Os limites dos pontos de parada (20%, 30% e 5 estados).

## A confirmar nas fontes
- Lista e tamanho dos arquivos no FTP.
- Nomes reais das colunas novas no arquivo e como vem quem não foi admitido no ano.
- Total oficial por UF.
- Códigos de família da CBO das 15 profissões.
- Publicação da população de 2025 por município.
