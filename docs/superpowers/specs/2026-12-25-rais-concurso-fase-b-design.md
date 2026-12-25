# Desenho da fase B: Brasil

Status: **aprovado em 2026-12-25.** O ponto marcado "A confirmar" (fase C) está em aberto. Continua o desenho de 2026-12-24: o que foi decidido na fase A vale aqui, salvo o que este documento muda.

## Objetivo
Levar o estudo do RJ para o Brasil inteiro, **só 2025**, e responder a quatro perguntas novas. Aprender modelo estrela e carga de volume maior no Databricks.

## Perguntas
| # | Pergunta | Fase |
|---|---|---|
| B1 | O concurso municipal só empata no Rio, ou no Brasil todo? | B |
| B2 | Em quais profissões o concurso compensa, e em quais não? | B |
| B3 | Quem corre mais risco de ser mandado embora? | B |
| B4 | Em cidade pequena, a prefeitura é o melhor emprego? | B |
| C1 | E contra o informal e o autônomo? | C |
| C2 | O servidor está entre os quantos por cento que mais ganham no Brasil? | C |

## Fora do escopo da fase B
- Outros anos e recortes de sexo e raça.
- Causa: continua sendo diferença entre grupos.
- PNAD Contínua: desenho próprio na fase C.

## Como cada pergunta será respondida

### B1. Municipal por estado
- Servidor municipal x celetista privado **do mesmo estado**, com a mesma escolaridade (médio e superior completo).
- Dois recortes: todos e até 36 meses. O segundo é o principal.
- Ganha, empata ou perde, com **empate** entre -5% e +5%.
- **26 estados:** o DF não tem município.
- Estado com mais de 20% de salário faltando em um dos lados aparece marcado e fica fora da contagem.
- **Tamanho da cidade:** além da diferença direta, a **ajustada**: o privado de cada estado repesado para ter a mesma distribuição de faixa de população do servidor municipal. Vale a regra de "Mesma distribuição de lugar".
- **Contagem dos estados:** ganha, empata ou perde só quando a diferença direta e a ajustada dão o **mesmo resultado**. Resultado diferente, ou cobertura abaixo de 90%, é **"depende da comparação"**, com o motivo, e continua no mapa em cor neutra. Ganha + empata + perde + depende + marcados por salário faltando = **26** (salário faltando tem precedência).
- Na parada dos resultados, mostrar as duas diferenças do RJ e dizer se o -2% da fase A se mantém. A página do Rio não muda sem perguntar.
- **CLT de prefeitura** fica fora de "servidor". É o grupo `celetista_publico` de esfera municipal (prefeitura, câmara, autarquia e fundação; estatais não entram). Peso por UF: CLT / (CLT + efetivos). Estado acima de 30% aparece marcado, e o documento mostra o resultado alternativo, com esses CLT somados aos efetivos.

### B2. Profissões
- Superior ou médio completo, conforme a profissão; **até 36 meses**; **separado por esfera**. O total das esferas pode existir na tabela, mas não vira manchete.
- Recorte com menos de 100 vínculos com salário, em qualquer dos dois lados, não aparece.
- Salário mensal e por hora.
- Lista fechada. Códigos da planilha "ocupação" do dicionário da RAIS (confirmado: a escolaridade de cada uma e os códigos deixados de fora):

| Profissão | Escolaridade | CBO | Fica de fora |
|---|---|---|---|
| Professor da educação básica | superior | 2311, 2312, 2313, 2321, 2392, 331105, 331205 | 331110 (auxiliar de desenvolvimento infantil) |
| Professor universitário | superior, mestrado e doutorado, **cada um em separado** | 2341 a 2349 | |
| Enfermeiro | superior | 2235 | |
| Técnico de enfermagem | médio | 322205, 322210, 322215, 322220, 322245 | auxiliares e instrumentador |
| Médico | superior | 2231, 2251, 2252, 2253 | |
| Dentista | superior | 2232 | |
| Psicólogo | superior | 2515 | |
| Assistente social | superior | 251605 | 251610 (economista doméstico) |
| Advogado | superior | 2410 | 2412 (procuradores) |
| Contador | superior | 252210 | auditor e perito |
| Engenheiro civil | superior | 2142 | |
| Analista de TI | superior | 2124 | |
| Técnico de TI | médio | 317105, 317110, 317120, 317205, 317210 | 317115 (máquinas CNC) |
| Assistente administrativo | médio | 411010 | 411005 (auxiliar de escritório) |
| Motorista | médio | 782305, 782310, 782405, 782410, 782415, 782510, 782515 | táxi e caminhoneiro autônomo |

- Os códigos 331105 e 331205 têm "nível médio" no nome, mas concentram muito professor municipal com superior (no RJ, 3312 é a maior família do município). Sem eles a profissão fica pela metade.

### B3. Quem é mandado embora
- População: quem **começou 2025 empregado** (mês de admissão 0), antes do filtro de ativos.
- Medida: de cada 100, quantos saíram, por motivo. A manchete soma 10 e 11. Conta vínculos, não pessoas.
- **Cuidado com os nomes do dicionário:** **11** é iniciativa do **empregador**; **21** é iniciativa do **empregado** ou exoneração a pedido.

| Grupo | Códigos |
|---|---|
| Não saiu | 00 |
| Mandado embora sem justa causa | 11 |
| Mandado embora com justa causa | 10 |
| Pediu para sair (20 é rescisão indireta) | 20, 21 |
| Acordo | 90 |
| Fim de contrato | 12 |
| Empresa encerrou (fora da manchete) | 24 |
| Morte do empregador | 65 |
| Não é perda de emprego | 22, 30 a 36, 40 |
| Aposentadoria, reforma ou morte do trabalhador | 50, 60, 62 a 64, 70 a 76, 78 a 82 |

- Código fora da tabela para a carga.
- **Abandonados** (mês de admissão 0, ativos e sem sinal de vida) ficam fora da conta principal. O documento mostra o resultado com eles dentro.
- **Queimados (RJ):** 1.181 servidores com código 11 em maio. Investigar e mostrar o resultado com e sem esses casos. A mesma busca roda no Brasil: município e mês em que o código 11 atinge mais de 100 servidores e mais de 5% dos servidores dali. Nada é removido sem aparecer.
- Comparar também dentro da mesma escolaridade.
- **Contrato:** no privado, o principal é o CLT por prazo indeterminado (tipos 10, 15, 20, 25); com os por prazo determinado fica como alternativa. Servidores (30 e 31) entram inteiros.
- **Tempo de casa:** recortes "todos" e "até 36 meses", medidos em 1º de janeiro de 2025: tempo de emprego menos os meses trabalhados em 2025 (o mês do desligamento, ou 12 para quem ficou). De -1 até 0 mês vira 0. Abaixo de -1, ou sem valor, o tempo é **não informado**: conta em "todos", fica fora do "até 36 meses" e a quantidade é mostrada.
- **Como a RAIS mede o tempo de quem saiu:** até o desligamento, não até 31/12. Verificado nos dados do RJ: entre admitidos em 2025 que saíram, o tempo é igual a (mês de saída - mês de admissão) com no máximo 1 mês de diferença; entre os que ficaram, a (12 - mês de admissão), idem. O dicionário só diz "tempo de emprego do trabalhador"; o manual não define. A data de saída é o fim do aviso prévio, mesmo indenizado (Manual da RAIS 2020).
- **A manchete só sai se valer também entre os recém-chegados:** a ordem entre privado e cada esfera de servidor tem de ser a mesma em "todos" e em "até 36 meses".

### B4. Tamanho da cidade
- Faixas: até 20 mil, 20 a 100 mil, 100 a 500 mil, acima de 500 mil habitantes.
- População: [estimativa_dou_2025](https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.ods), do IBGE, arquivo com data de 01/09/2025 no servidor. A RAIS usa código de 6 dígitos; a ligação será conferida município a município.
- Em cada faixa: (a) salário do servidor municipal x celetista privado, com a mesma escolaridade; (b) parte da prefeitura no emprego formal, com efetivos, comissionados, temporários e CLT separados.
- "Melhor emprego" é maior salário mediano. O risco de ser mandado embora vem da B3.

### Mesma distribuição de lugar (B2 e B4)
Servidor e privado se espalham de forma diferente pelo país. Além da diferença direta, calcular a **ajustada**:
- o privado é repesado para ter a mesma distribuição de UF e faixa de população do servidor (na B4, dentro de cada faixa, só a UF);
- o resultado é a mediana ponderada do privado;
- célula sem privado sai do peso, e a parte do servidor coberta é mostrada. Cobertura abaixo de 90% marca o recorte;
- o recorte só tem resultado (ganha, empata, perde) se a diferença direta e a ajustada concordarem, com empate entre -5% e +5% (limites incluídos, sem arredondar). Se discordarem, ou a cobertura ficar abaixo de 90%, é "depende da comparação", com o motivo, e **não vira título**. Vale para B1, B2 e B4.

Limite: o município é o do estabelecimento. Órgãos estaduais e federais tendem a registrar os vínculos na sede, o que distorce a faixa de cidade deles.

## Robustez, pedida depois da Parada 4 (2026-12-25)
- **Idade:** na B1, na B2 e na B0, uma terceira conta dá ao privado a mesma distribuição de lugar **e idade** (até 29, 30-39, 40-49, 50 ou mais) do servidor, com a cobertura mostrada. É teste: não muda resultado nem categoria.
- **Brasil por esfera (`b0_brasil`):** superior e médio, até 36 meses, municipal, estadual e federal contra o privado: direta, ajustada por lugar e por lugar e idade, com e sem o DF, e quantos novos servidores há em cada esfera.
- **Horas (B2):** mediana de horas contratadas dos dois lados. Se mais de 25% dos privados têm menos de 20 h por semana, o recorte é "muito horista" e o percentual mensal dele não vira título. O limite foi fixado antes de olhar o resultado.
- **Rio:** o -2% do municipal continua publicado, com a linha "Comparando cidades e idades parecidas, o municipal passa a +8%." no painel e no README, que cita também o +12% só com o lugar.

## Três regras de apresentação (decididas na Parada 2, 2026-12-25)
- **Militares, no Brasil todo:** em órgão público, se só uma das fontes (ocupação CBO do grupo 0 ou categoria 307/314) aponta militar, o grupo é `militar_nao_confirmado`, fora das comparações.
- **São Paulo:** o corte do CLT de prefeitura continua em 30%, mas o resultado de SP é sempre mostrado também com esses CLT somados aos efetivos, dizendo se a conclusão muda.
- **Brasília:** todo resultado federal de alcance nacional é mostrado com e sem o DF. Sem o DF tira o DF **dos dois lados**. Se a conclusão mudar, é "depende da comparação".
- **Poucos salários na B1:** estado com menos de 100 salários em um dos lados (e sem a marca de salário faltando) é "depende da comparação", motivo "poucos salários".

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
| Brasil (primeira aba) | municipal, estadual e federal contra o privado; faculdade primeiro, ensino médio embaixo |
| Rio: a exceção, Rio: por que muda | as páginas da fase A; "Nível médio" saiu do painel e fica na tag v1.0. Textos aprovados em docs/analises/fase-b-textos-do-painel.md |
| Estados (B1) | números grandes (ganha, empata, perde, depende da comparação) nas cores que o mapa usa, fazendo o papel da legenda, e o mapa por estado; "depende" em cor neutra, e marcados por salário faltando e DF identificáveis |
| Profissões (B2) | barras horizontais ordenadas pela diferença; mensal e por hora em páginas separadas, se as duas tiverem mensagem |
| Quem é mandado embora (B3) | colunas por grupo: de cada 100, quantos foram mandados embora |
| Cidades (B4) | as quatro faixas de população, servidor municipal x privado; embaixo, na mesma página, a parte da prefeitura no emprego |
| Como ler | uma só, para as fases A e B |

- **Mapa (atualizado):** o mapa nativo abriu no mundo inteiro, sem estados coloridos, e capturava a rolagem. Trocado por quadradinhos em Vega-Lite, um por estado, em posições fixas.
- **Mapa (ideia original, não usada):** os 27 nomes de estado estão na [tabela do Databricks](https://assets.docs.databricks.com/_extras/documents/state-province-names.csv), na coluna `name`, com acento. O DF não tem município e fica sem cor na B1. A testar: se o mapa nativo deixa esconder a legenda; se não, 26 barras.
- **Genie:** desligado no começo. As tabelas têm totais e recortes que se sobrepõem, e uma pergunta livre pode somar o que não se soma. Experimento opcional no fim, só sobre as tabelas b1 a b4, com 10 perguntas de resposta conhecida.
- Os gráficos continuam no bundle. A tela pode servir de rascunho, mas o que vale é o que está no repositório.

Ideias de páginas, filtros, mapa e Genie: vídeo "DASHBOARDS no Databricks AI BI em 2026", canal A Beleza dos Dados (https://www.youtube.com/watch?v=jSYfP_a04II).

## Critérios de pronto da fase B
- As quatro perguntas respondidas no README, com o número de vínculos de cada recorte.
- Todas as conferências abaixo passando.
- Do download ao painel seguindo só o README.

## Abordagem
Modelo estrela mais uma tabela pronta por pergunta. O painel lê só as tabelas prontas; a estrela serve para calculá-las e para perguntas novas. Descartadas: engordar a `gold.indicadores` (combinações demais) e calcular na tela (mediana sobre dezenas de milhões de linhas a cada clique).

## Modelo de dados
```
              dim_municipio (UF, região, população, faixa)
                    │
dim_ocupacao ── fato_vinculos ── dim_escolaridade
                    │
              dim_grupo (grupo, esfera)
```

| Tabela (schema `gold`) | Uma linha é | Para quê |
|---|---|---|
| `fato_vinculos` | um vínculo ativo em 31/12 e não abandonado | salário e tempo (B1, B2, B4) |
| `fato_desligamentos` | uma combinação de dimensões e motivo, com a contagem | B3, calculada antes do filtro de ativos |
| `dim_municipio`, `dim_ocupacao`, `dim_escolaridade`, `dim_grupo` | um item | descrever os fatos |
| `b1_estados`, `b2_profissoes`, `b3_desligamentos`, `b4_cidades` | uma linha do resultado | alimentar o painel |
| `indicadores` | como na fase A, **filtrada na UF 33** | o painel do Rio não muda |

Contagem pode ser somada, mediana não: os desligamentos ficam resumidos e o salário fica por vínculo. As regras continuam em um só arquivo, usado no PC e no Spark.

## Coleta
- Sete arquivos de vínculos, **por região** (MG/ES/RJ, SP, Sul, Nordeste, Centro-Oeste, Norte e `NI`), 3,8 GB compactados. Um por vez: baixar, testar, filtrar colunas e gravar um Parquet por UF.
- Colunas novas: motivo do desligamento, mês de admissão, mês de desligamento e tipo de admissão. Sexo e raça também, só para não refazer a coleta.
- O Brasil deve ter cerca de 85 milhões de linhas (estimativa pela proporção do RJ).

## Os 3.065 vínculos
A Tabela 5 do [sumário executivo](https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/sumario-executivo_rais-2025.pdf) soma 59.967.880 nas 27 UFs e 59.970.945 no Brasil. A diferença é o arquivo `NI`: ele tem **exatamente 3.065** vínculos ativos e não abandonados, todos com município 99 (não identificado). Contam no total do Brasil e em nenhuma UF; na B1 e na B4 aparecem como "não informado".

## Ordem de carga, com parada em cada degrau
0. **Tudo no PC primeiro**, sobre o Brasil, antes de gastar cota.
1. **RJ no pipeline novo.** Os 683 recortes da fase A têm que sair idênticos.
2. **Uma região pequena** (Norte), junto com o RJ, para medir tempo e cota.
3. **Brasil inteiro**, uma execução.

Se a cota não permitir o degrau 3, a alternativa é calcular por região. Decidir só se acontecer.

## Conferências
- Vínculos ativos e não abandonados por UF iguais à Tabela 5; `NI` igual a 3.065; soma igual a 59.970.945.
- Salário faltando por UF e esfera.
- PC x Databricks nas tabelas das quatro perguntas.
- Toda chave dos fatos existe na sua dimensão; o que não existir vai para "não informado".
- B1: os quatro grupos mais os marcados por salário faltando somam 26, em cada escolaridade e tempo de casa.
- Desligamentos: a soma dos grupos é igual ao total de quem começou o ano.
- Militares e cedidos por UF: as regras foram decididas olhando só o RJ.

## Pontos de parada
| Condição | O que fazer |
|---|---|
| Os números do RJ mudaram | parar |
| Contagem de uma UF ou do `NI` diferente da oficial | parar e explicar |
| Mais de 20% sem salário entre os servidores municipais em mais de 5 estados | parar: a B1 pode não se sustentar |
| Mais de 30% dos servidores municipais em ocupação genérica (411005; "assistente administrativo" não conta) | parar: rever a B2 |
| Código de desligamento fora da tabela | parar |
| Falha ou cota estourada no Databricks | parar, sem repetir |

## Fase C, só o rumo
PNAD Contínua anual de 2025, do IBGE. É pesquisa por **amostra**: exige os pesos e margem de erro, e só se compara com a RAIS em resultados agregados. C1 inclui sem carteira e conta própria. C2 localiza a mediana do servidor na distribuição de rendimento do país. A confirmar: se a pesquisa separa estatutário de militar.

O e-mail no histórico e "o que eu aprendi" ficam para antes de tornar o repositório público. Não impedem a fase B.
