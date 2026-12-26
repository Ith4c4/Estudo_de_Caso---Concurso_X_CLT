# Estudo de caso: concurso ou CLT?

[![Testes](https://github.com/Ith4c4/Estudo_de_Caso---Concurso_X_CLT/actions/workflows/testes.yml/badge.svg?branch=main)](https://github.com/Ith4c4/Estudo_de_Caso---Concurso_X_CLT/actions/workflows/testes.yml)

**Servidor público ganha mais que CLT? Uma resposta com os dados de quase 60 milhões de empregos formais do Brasil, em 2025.**

Projeto de engenharia de dados em Databricks, do dado bruto do governo ao painel. Autor: Raphael ([Ith4c4](https://github.com/Ith4c4)).

**Em números:** 91,7 milhões de registros brutos, 60 milhões de vínculos analisados e 308 testes automatizados. **Ferramentas:** Python, SQL, PySpark, Databricks, DuckDB, Unity Catalog e pytest.

## Sumário

- [Contexto](#contexto)
- [As perguntas](#as-perguntas)
- [A resposta](#a-resposta)
- [Quatro perguntas sobre o Brasil](#quatro-perguntas-sobre-o-brasil)
  - [1. Em quantos estados o servidor municipal novo ganha mais que o privado?](#1-em-quantos-estados-o-servidor-municipal-novo-ganha-mais-que-o-privado)
  - [2. Em quais profissões?](#2-em-quais-profissões)
  - [3. O servidor novo é mandado embora?](#3-o-servidor-novo-é-mandado-embora)
  - [4. A prefeitura vale mais a pena na cidade pequena?](#4-a-prefeitura-vale-mais-a-pena-na-cidade-pequena)
- [E com mais tempo de casa?](#e-com-mais-tempo-de-casa)
- [A exceção: o Rio de Janeiro](#a-exceção-o-rio-de-janeiro)
- [Bônus: e quem trabalha sem carteira ou por conta própria?](#bônus-e-quem-trabalha-sem-carteira-ou-por-conta-própria)
- [Arquitetura](#arquitetura)
- [Como conferi](#como-conferi)
- [Evidências](#evidências)
- [Como rodar](#como-rodar)
- [Limites](#limites)
- [O que eu aprendi](#o-que-eu-aprendi)
- [Etapas do projeto](#etapas-do-projeto)
- [Licença](#licença)

## Contexto

### O problema

No Brasil existe uma cultura de que concursado ganha mais e que passar em concurso é ficar bem de vida. Muita gente organiza anos de estudo em volta dessa ideia, mas quase sempre a conversa se apoia em casos conhecidos: o salário alto de um cargo federal, o vizinho que passou, o edital que saiu na notícia.

Só que "concurso" não é uma coisa só. Tem prefeitura, estado e União, com salários bem diferentes. E o emprego com carteira assinada também muda conforme a profissão, a cidade e o tempo de casa.

Este estudo troca a impressão por dados: compara quanto ganha quem entrou há pouco tempo no serviço público e quem entrou há pouco tempo numa empresa privada. Serve para quem está em dúvida entre os dois caminhos.

### Os dados

A fonte é a [RAIS 2025](https://www.gov.br/trabalho-e-emprego/pt-br/assuntos/estatisticas-trabalho/rais/rais-2025/SumrioExecutivo_RAIS20251.pdf), a declaração anual e obrigatória em que os empregadores informam seus vínculos de trabalho ao governo. O Ministério do Trabalho e Emprego publica esses dados sem identificar as pessoas. Foram analisados 59.970.945 vínculos ativos em 31/12/2025.

### O que é comparado

- **Concurso:** o servidor estatutário efetivo, separado em municipal, estadual e federal. A RAIS não diz quem fez concurso, então essa é a aproximação usada.
- **CLT:** o empregado com carteira assinada em empresa privada.
- **Mesmo ponto de partida:** a comparação principal é entre pessoas com a mesma escolaridade e até 3 anos de casa.

## As perguntas

| Pergunta | Resposta curta |
|---|---|
| [**Servidor público ganha mais que CLT?**](#a-resposta) | No geral, sim, nas três esferas. Mas só 13 de cada 100 servidores novos com faculdade estão no federal, que paga muito mais. |
| [Em quantos estados o servidor municipal ganha mais?](#1-em-quantos-estados-o-servidor-municipal-novo-ganha-mais-que-o-privado) | Em 23 dos 26, com faculdade. |
| [Em quais profissões?](#2-em-quais-profissões) | No salário do mês, em 14 de 15. Por hora, em 11, e o médico perde. |
| [O servidor novo é mandado embora?](#3-o-servidor-novo-é-mandado-embora) | Muito menos: 2,5 em cada 100, contra 23 no privado. |
| [A prefeitura vale mais a pena na cidade pequena?](#4-a-prefeitura-vale-mais-a-pena-na-cidade-pequena) | Não. Ela paga mais em cidades de todos os tamanhos, mas a vantagem não é maior nas pequenas. |
| [E com mais tempo de casa?](#e-com-mais-tempo-de-casa) | Com faculdade e de 3 a 5 anos de casa, o CLT já ganha mais que o servidor municipal novo. |
| [Existe exceção?](#a-exceção-o-rio-de-janeiro) | O Rio de Janeiro: lá o município paga quase o mesmo que o privado. |

## A resposta

**No geral, sim: no Brasil, o servidor novo ganha mais que o empregado privado nas três esferas.** Mas só 13 de cada 100 estão no federal, que paga muito mais.

Quem tem faculdade e até 3 anos de casa, em 2025:

| Onde trabalha | Salário | Sobre o privado | Comparando cidades e idades parecidas | Vínculos |
|---|---|---|---|---|
| Empresa privada | R$ 3.726 | referência | referência | 4.949.957 |
| Município | R$ 4.422 | +19% | +31% | 404.850 |
| Estado | R$ 7.639 | +105% | +101% | 202.131 |
| União (federal) | R$ 16.815 | +351% | +331% | 89.730 |

No ensino médio, a vantagem é de +31% no município, +190% no estado e +238% na União, contra R$ 2.096 no privado (16.769.165 vínculos privados; 242.414, 38.338 e 9.252 de servidores). Sem o Distrito Federal, o federal com faculdade cai de +351% para +293%.

![Aba Resposta do painel](docs/imagens/painel-resposta.png)

**Como ler os números:**
- **Salário** é a mediana da remuneração média mensal do ano: metade ganha menos, metade ganha mais.
- Cada linha da RAIS é um **vínculo** de emprego, não uma pessoa.
- **Servidor** é o estatutário efetivo (aproximação para "concursado"). **Privado** é o CLT de empresa que não é pública nem estatal.
- **Servidor novo** tem até 3 anos de casa em 31/12/2025. O privado da comparação também.

## Quatro perguntas sobre o Brasil

### 1. Em quantos estados o servidor municipal novo ganha mais que o privado?

**Com faculdade, em 23 dos 26 estados. Não perde em nenhum.** Em 2 o resultado depende de como se compara (Rio de Janeiro e Espírito Santo) e em 1 falta salário (Amapá). No ensino médio: ganha em 22, empata em 2 (Tocantins e Alagoas), depende em 1 (Amapá) e falta salário em 1 (Maranhão). O Distrito Federal não tem município.

Vínculos com faculdade: 404.850 de servidores e 4.805.715 privados. No ensino médio: 242.414 e 16.435.321.

Comparando também a idade, o Amazonas com faculdade cai para +2%, na faixa do empate. Em São Paulo, 28% dos servidores municipais são CLT da prefeitura: contando esses, a diferença cai de +13% para +7% e o estado continua ganhando.

![Aba Estados e cidades do painel](docs/imagens/painel-estados.png)

### 2. Em quais profissões?

**No salário do mês, o servidor ganha em 14 de 15 profissões.** A exceção é o engenheiro civil, que depende da comparação.

**Por hora contratada o quadro muda:** ganha em 11, perde em 1 (médico) e depende em 3 (engenheiro civil, dentista e professor universitário com graduação ou mestrado; com doutorado, ganha). O motivo está nas horas: o médico do privado tem mediana de 22 horas por semana, e o servidor, de 40. Muitos médicos trabalham como PJ ou autônomos e não aparecem na RAIS.

Vínculos nas 15 profissões: 436.203 de servidores e 2.746.181 privados.

![Aba Profissões do painel](docs/imagens/painel-profissoes.png)

### 3. O servidor novo é mandado embora?

**Muito menos.** Entre quem começou 2025 empregado, com até 3 anos de casa, de cada 100 foram mandados embora (com ou sem justa causa):

| Grupo | Mandados embora em 100 | Vínculos |
|---|---|---|
| Servidor | 2,5 | 970.529 |
| CLT de órgão público | 3,4 | 378.361 |
| Temporário | 7,2 | 1.799.865 |
| Empresa privada | 23,0 | 26.376.305 |
| Comissionado | 30,6 | 492.592 |

Pedido de demissão, acordo, fim de contrato e empresa encerrada ficam de fora.

### 4. A prefeitura vale mais a pena na cidade pequena?

**Não.** A prefeitura paga mais que o privado em cidades de todos os tamanhos, mas a vantagem não é maior nas pequenas.

| Habitantes | Com faculdade | Vínculos (servidor / privado) | Ensino médio | Vínculos (servidor / privado) |
|---|---|---|---|---|
| até 20 mil | +23% | 84.505 / 182.272 | +12% | 65.016 / 1.096.656 |
| 20 a 100 mil | +35% | 111.509 / 673.642 | +22% | 77.725 / 3.284.671 |
| 100 a 500 mil | +35% | 120.779 / 1.353.532 | +34% | 63.118 / 5.196.496 |
| acima de 500 mil | +25% | 88.057 / 2.596.269 | +81% | 36.555 / 6.857.498 |

O que muda na cidade pequena é o peso da prefeitura: nas de até 20 mil habitantes ela é 37% do emprego formal (19 de cada 100 são de servidor efetivo), contra 5% nas acima de 500 mil. Sem o Distrito Federal.

Tabelas completas: [resultados da fase B](docs/analises/fase-b-resultados.md).

## E com mais tempo de casa?

**Com 3 a 5 anos de casa, o CLT privado (R$ 4.802) já ganha mais que o servidor municipal novo, de até 3 anos (R$ 4.422).** Na mesma faixa de 3 a 5 anos, o municipal ainda ganha mais (R$ 5.019). Isso não vale para estadual e federal: os novos ganham R$ 7.639 e R$ 16.815, bem acima do CLT com 3 a 5 anos. Só o CLT com mais de 20 anos (R$ 8.718) passa o estadual novo.

Brasil, superior completo: salário e, entre parênteses, o número de vínculos.

| Tempo de casa | Privado | Municipal | Estadual | Federal |
|---|---|---|---|---|
| até 3 anos | R$ 3.726 (4.949.957) | R$ 4.422 (404.850) | R$ 7.639 (202.131) | R$ 16.815 (89.730) |
| 3 a 5 anos | R$ 4.802 (1.318.635) | R$ 5.019 (145.320) | R$ 7.571 (50.600) | R$ 14.538* (23.767) |
| 5 a 10 anos | R$ 5.143 (1.188.984) | R$ 5.392 (318.978) | R$ 6.825 (169.902) | R$ 14.351* (60.794) |
| 10 a 20 anos | R$ 6.209 (835.572) | R$ 6.127 (801.153) | R$ 8.426 (517.991) | R$ 17.278 (173.221) |
| mais de 20 anos | R$ 8.718 (245.332) | R$ 7.213 (577.732) | R$ 10.064 (458.574) | R$ 19.495* (132.795) |

\* Mais de 20% dos vínculos da célula estão sem salário informado: não tire conclusão desse valor.

É uma foto de 2025, com pessoas diferentes em cada faixa, não a evolução do salário de alguém. **Essa conta foi feita só no PC**: não está no Databricks nem no painel. Com o Rio e os percentuais sem salário: [tempo de casa](docs/analises/tempo-de-casa.md).

## A exceção: o Rio de Janeiro

**No Rio, o servidor municipal novo com faculdade ganha quase o mesmo que o privado: R$ 3.588 contra R$ 3.652 (-2%)**, com 26.614 vínculos de servidor e 411.124 privados. É o único estado em que essa conta direta dá negativo.

Ela mistura cidades grandes e pequenas e idades diferentes. Comparando cidades e idades parecidas, o município passa a +8%; só com cidades de tamanho parecido, +12%. Por isso o Rio entra como "depende", não como "perde".

Nas outras esferas do Rio, o estadual ganha 72% a mais (7.488 vínculos) e o federal, 261% (6.226). A primeira fase do projeto foi só sobre o Rio: [primeiros números](docs/analises/primeira-resposta.md) e [idade, tempo de emprego, mestres e doutores](docs/analises/idade-tempo-e-pos.md).

## Bônus: e quem trabalha sem carteira ou por conta própria?

A RAIS só enxerga o emprego formal. Para ver o resto, usei outra fonte: a PNAD Contínua, pesquisa do IBGE que entrevista as pessoas em casa (4º trimestre de 2025).

| Grupo | Ensino médio, por mês | Faculdade, por mês | Faculdade, por hora |
|---|---|---|---|
| Servidor estatutário | R$ 2.700 | R$ 5.230 | R$ 34,62 |
| Conta própria com CNPJ | R$ 3.000 | R$ 5.000 | R$ 28,85 |
| CLT privado | R$ 2.000 | R$ 4.000 | R$ 23,08 |
| Sem carteira | R$ 1.518 | R$ 4.000 | R$ 26,22 |
| Conta própria sem CNPJ | R$ 1.600 | R$ 3.000 | R$ 21,63 |

![Renda mediana por mês de cada grupo, com ensino médio e com faculdade](docs/imagens/bonus-renda.png)

- **Com faculdade, entre servidor e conta própria com CNPJ, a diferença no mês cabe na margem de erro.** Por hora, o servidor ganha 20% a mais.
- **Com ensino médio, quem tem CNPJ passa o servidor no mês.** Por hora, a diferença cabe na margem de erro.
- **Com faculdade, a carteira não muda o salário do mês:** R$ 4.000 com ou sem ela. Por hora, quem não tem carteira ganha 14% a mais.

Mas o salário não conta tudo. O CLT ainda tem 13º, férias, FGTS e vale-transporte, e muitas vezes alimentação e plano de saúde. Quem trabalha sem carteira tem que pensar nisso tudo por conta própria, inclusive no INSS.

Esses números não se comparam com os da RAIS: aqui a renda é declarada pela pessoa e entra gente com qualquer tempo de casa. Consultas em [src/bonus/consultas](src/bonus/consultas), margens de erro e método em [bonus-pnad.md](docs/analises/bonus-pnad.md).

## Arquitetura

```
RAIS (FTP do governo)          7 arquivos .7z (3,8 GB)
        │
        ▼
PC: filtrar.py                 um Parquet por estado, só com as colunas usadas (1,5 GB)
        │  upload                     + tabela de municípios com a população do IBGE
        ▼
Volume no Unity Catalog        guarda os arquivos no Databricks
        │
        ▼
bronze.vinculos                cópia fiel, sem mexer           91.710.262 linhas
        │
        ▼
silver.vinculos                classifica (grupo, esfera,      59.970.945 linhas
        │                      escolaridade) e tira quem não entra
        ▼
gold.fato_* e gold.dim_*       modelo estrela
gold.b0 a b4, gold.indicadores respostas prontas (Brasil e Rio)
        │
        ▼
Dashboard AI/BI                só lê a gold
```

O pipeline é um Lakeflow Spark Declarative Pipeline, publicado por Databricks Asset Bundle. As regras de classificação estão em [regras.py](src/pipeline/regras.py) e as das quatro perguntas em [perguntas.py](src/pipeline/perguntas.py), usadas iguais no PC (DuckDB) e no Databricks (Spark). O Brasil inteiro rodou uma vez na Free Edition, em 16 minutos.

O painel tem seis abas, em tema claro: **Resposta** (o resumo), **Estados e cidades**, **Profissões** (com um filtro para ver por hora ou por mês), **Demissões**, **Rio** e **Como ler**.

## Como conferi

1. **Total oficial:** os vínculos analisados de cada uma das 27 UFs, e os 3.065 sem município, batem com a Tabela 5 do sumário executivo da RAIS 2025: 59.970.945.
2. **PC x Databricks:** os mesmos arquivos passam pelas mesmas regras nos dois lugares, e os resultados são comparados ([conferir.py](src/ingestao/conferir.py), [conferir_b.py](src/ingestao/conferir_b.py)).
3. **Painel:** os números que as páginas mostram, inclusive os escritos nos textos, são comparados com o calculado no PC ([conferir_dashboard.py](src/ingestao/conferir_dashboard.py)). Ficam fora as idades medianas e o salário mínimo.
4. **Testes automatizados** das regras, do filtro e do painel, com linhas inventadas (`pytest`).
5. **Sensibilidade:** com faculdade, a prefeitura ganha em 23 estados com limite de empate de 3% ou 5%, e em 21 com 10%. O ajuste por cidade e idade encontra privados para comparar com 100% dos servidores novos com salário informado, nas três esferas, no ensino médio e com faculdade.
6. **Arquivos de origem:** [fontes.csv](docs/fontes.csv) guarda o endereço, a data, o tamanho e o SHA-256 (a impressão digital) dos 11 arquivos baixados, e [conferir_fontes.py](src/ingestao/conferir_fontes.py) diz se cada um bate, mudou ou falta. A data é a do arquivo no PC.

Decisões que mudaram o resultado: só conta como militar quem tem ocupação **e** categoria militar ([conferência](docs/analises/conferencia-fase-a.md)); servidores cedidos saem da comparação, pela suspeita de contagem dupla; CLT de estatais e órgãos públicos não é "privado"; vínculos abandonados saem pela regra oficial da RAIS.

## Evidências

Tudo o que está aqui foi criado no Unity Catalog, no catálogo `rais_concurso`.

### Árvore do catálogo

```
rais_concurso
├── bronze
│   ├── vinculos
│   └── rais_concurso_arquivos (volume)
├── silver
│   └── vinculos
└── gold
    ├── fato_vinculos, fato_desligamentos
    ├── dim_municipio, dim_ocupacao, dim_escolaridade, dim_grupo
    └── b0_brasil, b1_estados, b2_profissoes, b3_desligamentos, b4_cidades, indicadores
```

![Árvore do catálogo no Databricks](docs/imagens/banco-arvore.png)

### Modelo estrela (gold)

```mermaid
erDiagram
    dim_municipio |o--o{ fato_vinculos : municipio
    dim_ocupacao ||--o{ fato_vinculos : cbo
    dim_escolaridade ||--o{ fato_vinculos : escolaridade
    dim_grupo ||--o{ fato_vinculos : "grupo, esfera"
    dim_municipio |o--o{ fato_desligamentos : municipio
    dim_escolaridade ||--o{ fato_desligamentos : escolaridade
    dim_grupo ||--o{ fato_desligamentos : "grupo, esfera"

    fato_vinculos {
        string municipio FK
        string cbo FK
        string escolaridade FK
        string grupo FK
        string esfera FK
        double salario
        double horas
        boolean ate_36
    }
    fato_desligamentos {
        string municipio FK
        string escolaridade FK
        string grupo FK
        string esfera FK
        string motivo_grupo
        bigint vinculos
    }
    dim_municipio {
        string municipio PK
        string nome
        string uf
        bigint populacao
        string faixa
    }
    dim_ocupacao {
        string cbo PK
        string profissao
    }
    dim_escolaridade {
        string escolaridade PK
    }
    dim_grupo {
        string grupo PK
        string esfera PK
    }
```

O diagrama mostra só os campos principais. As ligações são lógicas: o banco não declara chave primária nem estrangeira. `fato_vinculos` tem um vínculo analisado por linha; `fato_desligamentos` conta quem começou o ano empregado, por combinação. Só o município fica sem par, quando não é identificado (3.065 vínculos em `fato_vinculos`).

### Catálogo de dados

As 189 colunas das 14 tabelas têm comentário dentro do Unity Catalog, com domínio e unidade ([03_comentarios.sql](src/setup/03_comentarios.sql)). Fontes: o dicionário oficial da RAIS 2025, a [Tabela 01 do eSocial](https://www.gov.br/esocial/pt-br/documentacao-tecnica/leiautes-esocial-versao-s-1-3-nt-06-2026-rev-09-04-2026/tabelas.html) e as regras do código. Três códigos aparecem nos dados sem significado confirmado, e o comentário diz isso: `horas` = 99, `tipo_admissao` = 5 e `tipo_vinculo` = 999.

O `horas` = 99 é o que pesa: está em 3% dos vínculos privados e, se for preenchimento e não jornada, baixa o salário por hora deles. Sem essas linhas, a diferença por hora nas 15 profissões muda até 9 pontos na conta direta e 6 na ajustada, sem trocar de sinal, e a classificação (ganha, empata, perde ou depende) não muda em nenhuma, no conjunto ou por esfera.

Uma tabela transcrita, `gold.fato_vinculos`.

**Grão:** um vínculo ativo em 31/12 e não abandonado.

| Coluna | Tipo | Descrição e domínio |
|---|---|---|
| `ano` | int | Ano da RAIS (2025) |
| `uf` | string | Código IBGE da unidade da federação, 2 dígitos. 99 é não identificado |
| `municipio` | string | Código do município, liga em dim_municipio. 999999 é não identificado |
| `faixa` | string | Faixa de população do município: até 20 mil, 20 a 100 mil, 100 a 500 mil, acima de 500 mil, ou não informado |
| `grupo` | string | Grupo do vínculo: militar, militar_nao_confirmado, servidor_cedido, servidor (estatutário efetivo), comissionado, temporario_publico, celetista_publico, celetista_privado, outros |
| `esfera` | string | Esfera: federal, estadual, municipal, nao_se_aplica (CLT privado), nao_classificado |
| `escolaridade` | string | Nível: Analfabeto, Até o 5º ano incompleto, 5º ano completo, 6º ao 9º ano incompleto, Fundamental completo, Médio incompleto, Médio completo, Superior incompleto, Superior completo, Mestrado, Doutorado, ignorada |
| `cbo` | string | Ocupação CBO 2002, liga em dim_ocupacao |
| `profissao` | string | Profissão estudada (Professor da educação básica, Professor universitário, Enfermeiro, Técnico de enfermagem, Médico, Dentista, Psicólogo, Assistente social, Advogado, Contador, Engenheiro civil, Analista de TI, Técnico de TI, Assistente administrativo, Motorista). Nulo fora delas |
| `ate_36` | boolean | Verdadeiro se tem até 36 meses no emprego em 31/12. Falso inclui tempo não informado |
| `salario` | double | Remuneração média mensal do ano, em reais nominais. Nulo quando não informada |
| `salario_hora` | double | Reais por hora contratada. Nulo sem salário ou sem horas |
| `horas` | double | Horas contratadas por semana, de 0 a 99. O valor 99 é muito frequente no CLT privado e o dicionário não diz o que significa: não confirmado |
| `faixa_idade` | string | até 29, 30 a 39, 40 a 49, 50 ou mais, ou não informada |

![Catálogo de uma tabela no Catalog Explorer](docs/imagens/banco-catalogo.png)

### Auditoria do catálogo

A consulta [04_auditoria.sql](src/setup/04_auditoria.sql) procura no `information_schema` colunas sem comentário em bronze, silver e gold:

```sql
SELECT c.table_schema, c.table_name, c.column_name
FROM rais_concurso.information_schema.columns AS c
JOIN rais_concurso.information_schema.tables AS t USING (table_schema, table_name)
WHERE c.table_schema IN ('bronze', 'silver', 'gold')
  AND t.table_type = 'MATERIALIZED_VIEW'
  AND (c.comment IS NULL OR trim(c.comment) = '')
ORDER BY c.table_schema, c.table_name, c.ordinal_position;
```

Voltou **zero linhas**, e o mesmo filtro cobre 14 tabelas e 189 colunas. O filtro `MATERIALIZED_VIEW` deixa de fora as tabelas internas que o pipeline cria (`__materialization_*`, `event_log_*`).

![Auditoria voltando zero linhas](docs/imagens/banco-auditoria.png)

### Pipeline e linhas descartadas

Da bronze para a silver saem 31.739.317 linhas, por duas regras de qualidade do pipeline:

| Regra | Linhas descartadas |
|---|---|
| `ativo_em_31_12`: não estava ativo em 31/12 | 31.018.492 |
| `nao_abandonado`: ativo, mas abandonado | 720.825 |
| **Total** (91.710.262 − 59.970.945) | **31.739.317** |

![Grafo do pipeline com as linhas descartadas](docs/imagens/banco-pipeline.png)

### Linhagem

`bronze.vinculos` alimenta `silver.vinculos` e, direto, `fato_desligamentos` (que precisa de quem saiu durante o ano). Da silver saem `fato_vinculos` (junto com `dim_municipio`) e `indicadores`. De `fato_vinculos` saem as outras três dimensões e `b0`, `b1`, `b2` e `b4`; de `fato_desligamentos` sai `b3`.

![Linhagem no Unity Catalog](docs/imagens/banco-linhagem.png)

## Como rodar

Comandos em PowerShell. Precisa de Git, [Python 3.14](https://www.python.org/downloads/), [7-Zip](https://www.7-zip.org/) e cerca de 10 GB livres. Os dados não vêm no repositório.

Copie cada bloco inteiro, do `& {` ao `}`: se um comando falhar, a mensagem aparece e os seguintes do bloco não rodam. Só passe ao bloco seguinte se o anterior terminar sem erro.

### 1. Preparar o ambiente e rodar os testes

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    git clone https://github.com/Ith4c4/Estudo_de_Caso---Concurso_X_CLT.git; Parar-SeFalhou
    cd Estudo_de_Caso---Concurso_X_CLT
    py -3.14 -m venv .venv; Parar-SeFalhou
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt; Parar-SeFalhou
    .\.venv\Scripts\python.exe -m pytest; Parar-SeFalhou
}
```

### 2. Baixar os dados oficiais (3,8 GB)

O último comando compara os arquivos com os que usei. Se um arquivo não bater, ou o download falhou ou o órgão publicou uma versão nova, e os números podem mudar.

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    $ftp = "ftp://ftp.mtps.gov.br/pdet/microdados/RAIS"
    curl.exe --fail --create-dirs -o dados\dicionario\layout.xlsx "$ftp/Layouts/v%EDnculos/RAIS_vinculos_layout2023a2025.xlsx"; Parar-SeFalhou
    foreach ($regiao in "NORTE", "NORDESTE", "MG_ES_RJ", "SP", "SUL", "CENTRO_OESTE", "NI") {
        $arquivo = "dados\brutos\2025\RAIS_VINC_PUB_$regiao.7z"
        curl.exe --fail --create-dirs -o $arquivo "$ftp/2025/RAIS_VINC_PUB_$regiao.7z"; Parar-SeFalhou
        & "C:\Program Files\7-Zip\7z.exe" t $arquivo; Parar-SeFalhou   # confere o download
    }
    $ibge = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.ods"
    curl.exe --fail --create-dirs -o dados\brutos\ibge\estimativa_dou_2025.ods $ibge; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir_fontes.py dados\brutos\2025 dados\dicionario dados\brutos\ibge; Parar-SeFalhou
}
```

### 3. Filtrar e calcular no PC

Se o 7-Zip estiver em outra pasta, informe o caminho do `7z.exe` em `$env:SEVENZIP`. A última etapa leva cerca de 30 minutos.

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    $env:PYTHONIOENCODING = "utf-8"
    foreach ($regiao in "NORTE", "NORDESTE", "MG_ES_RJ", "SP", "SUL", "CENTRO_OESTE", "NI") {
        .\.venv\Scripts\python.exe src\ingestao\filtrar.py --ano 2025 --regiao $regiao; Parar-SeFalhou   # um Parquet por UF
    }
    .\.venv\Scripts\python.exe src\ingestao\filtrar.py --ano 2025 --uf 33; Parar-SeFalhou   # o RJ, usado nas conferências dele
    .\.venv\Scripts\python.exe src\ingestao\conferir_uf.py; Parar-SeFalhou   # total oficial por UF
    .\.venv\Scripts\python.exe src\ingestao\populacao.py; Parar-SeFalhou   # tabela de municípios
    .\.venv\Scripts\python.exe src\ingestao\calcular_b.py; Parar-SeFalhou   # as quatro perguntas
}
```

### 4. Levar para o Databricks

Precisa de uma conta (a Free Edition basta) e do [Databricks CLI](https://docs.databricks.com/dev-tools/cli/install). Os comandos usam um perfil chamado `free`.

**Antes, troque pelos seus dados:** o endereço do workspace em [databricks.yml](databricks.yml) e o `warehouse_id` em [rais_concurso_dashboard.yml](resources/rais_concurso_dashboard.yml) (`databricks warehouses list --profile free`).

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    databricks auth login --host https://SEU-WORKSPACE.cloud.databricks.com --profile free; Parar-SeFalhou

    # catálogo, schemas e volume (o CLI envia um comando SQL por vez)
    foreach ($arquivo in "src\setup\01_catalogo.sql", "src\setup\02_volume.sql") {
        $sql = (Get-Content $arquivo -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
        foreach ($comando in ($sql -split ';' | Where-Object { $_.Trim() })) {
            databricks experimental aitools tools query $comando.Trim() --profile free; Parar-SeFalhou
        }
    }

    # os 28 Parquet (27 UFs e o sem município) e a tabela de municípios
    $volume = "dbfs:/Volumes/rais_concurso/bronze/rais_concurso_arquivos"
    databricks fs mkdir "$volume/brasil/ano=2025" --profile free; Parar-SeFalhou
    databricks fs mkdir "$volume/dimensoes" --profile free; Parar-SeFalhou
    foreach ($parquet in Get-ChildItem dados\parquet\brasil\ano=2025\*.parquet) {
        databricks fs cp $parquet.FullName "$volume/brasil/ano=2025/$($parquet.Name)" --overwrite --profile free; Parar-SeFalhou
    }
    databricks fs cp dados\parquet\dimensoes\dim_municipio.parquet "$volume/dimensoes/dim_municipio.parquet" --overwrite --profile free; Parar-SeFalhou

    # publicar o pipeline e o painel, e rodar o pipeline
    databricks bundle validate --strict -t free; Parar-SeFalhou
    databricks bundle deploy -t free; Parar-SeFalhou
    databricks bundle run rais_concurso_pipeline -t free; Parar-SeFalhou

    # comentário das colunas e auditoria (as tabelas só existem depois do pipeline)
    $sql = (Get-Content src\setup\03_comentarios.sql -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
    foreach ($comando in ($sql -split ';' | Where-Object { $_.Trim() })) {
        databricks experimental aitools tools query $comando.Trim() --profile free; Parar-SeFalhou
    }
    $sql = (Get-Content src\setup\04_auditoria.sql -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
    databricks experimental aitools tools query $sql.Trim().TrimEnd(';') --profile free; Parar-SeFalhou   # tem que voltar []
}
```

Os comentários ficam no banco; pela documentação da Databricks, o pipeline os preserva nas próximas execuções (não testado aqui).

O painel fica como rascunho no workspace; publique pelo botão **Publish**, sem credenciais embutidas (quem abre precisa de permissão nos dados).

### 5. Conferir o Databricks contra o PC

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    $env:PYTHONIOENCODING = "utf-8"
    .\.venv\Scripts\python.exe src\ingestao\conferir_uf.py databricks; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir.py brasil; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir_b.py; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir_dashboard.py; Parar-SeFalhou
}
```

Para regravar os relatórios em `docs\analises`: `resultados_b.py` (fase B), `resultados.py` (Rio) e `tempo_de_casa.py` (tempo de casa). Se `git diff` não mostrar mudança, você chegou ao mesmo resultado. Para testar o pipeline com pouco dado, `src\ingestao\amostra.py` gera uma amostra; envie-a para a pasta `amostra` do volume e aponte `rais.origem` para ela em [rais_concurso_pipeline.yml](resources/rais_concurso_pipeline.yml).

### 6. Bônus: PNAD Contínua

Independe dos blocos 2, 3 e 5. Do bloco 4, precisa só do login e do catálogo. São 212 MB de download e 1,8 GB em disco. Os arquivos baixados também são comparados com os que usei, antes do cálculo. Se um arquivo não bater, ou o download falhou ou o órgão publicou uma versão nova, e os números podem mudar.

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }
    function Enviar-Sql($arquivo) {
        $sql = (Get-Content $arquivo -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
        foreach ($comando in ($sql -split ';' | Where-Object { $_.Trim() })) {
            databricks experimental aitools tools query $comando.Trim() --profile free; Parar-SeFalhou
        }
    }

    $env:PYTHONIOENCODING = "utf-8"
    $ibge = "https://ftp.ibge.gov.br/Trabalho_e_Rendimento/Pesquisa_Nacional_por_Amostra_de_Domicilios_continua/Trimestral/Microdados"
    foreach ($zip in "2025/PNADC_042025.zip", "Documentacao/Dicionario_e_input_20221031.zip") {
        $destino = "dados\brutos\pnadc\" + ($zip -split "/")[1]
        curl.exe --fail --create-dirs -o $destino "$ibge/$zip"; Parar-SeFalhou
        & "C:\Program Files\7-Zip\7z.exe" x -y -odados\brutos\pnadc $destino; Parar-SeFalhou
    }
    .\.venv\Scripts\python.exe src\ingestao\conferir_fontes.py dados\brutos\pnadc; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\bonus\margens.py; Parar-SeFalhou   # confere com o IBGE e grava docs\analises\bonus-pnad.md
    .\.venv\Scripts\python.exe src\bonus\pnad.py; Parar-SeFalhou   # o Parquet dos cinco grupos

    Enviar-Sql src\setup\05_bonus_schema.sql
    databricks fs cp dados\parquet\bonus\trabalhadores.parquet dbfs:/Volumes/rais_concurso/bonus_pnad/arquivos/trabalhadores.parquet --overwrite --profile free; Parar-SeFalhou
    Enviar-Sql src\setup\06_bonus_tabela.sql
}
```

Este bloco rodou inteiro em 26/12/2026, com o ambiente, o login e o catálogo que já existiam. O comando do `conferir_fontes.py` entrou depois e foi testado à parte.

### O que foi testado do zero

Em 25/12/2026, num clone novo: o bloco 1, como está escrito (instalação e testes: 272 passaram e 1 foi pulado, o que lê o dicionário ainda não baixado), e `databricks bundle validate --strict -t free`, com um login que já existia na máquina. O `pip` usou pacotes já guardados em cache.

**Não foi testado do zero:** os blocos 2 a 5 (download, filtro, cálculo no PC, login, criação do catálogo, envio, deploy, pipeline, publicação do painel e conferências). Essas etapas rodaram no ambiente original, em partes, e não seguindo estes blocos de ponta a ponta.

## Limites

- A RAIS não diz quem passou em concurso: o vínculo estatutário efetivo é usado como aproximação.
- A comparação mostra diferença entre grupos, não o efeito de passar em concurso.
- Só emprego formal. PJ, autônomos e informais não aparecem.
- Estabilidade, aposentadoria, FGTS e benefícios não entram: a comparação é de salário, tempo de emprego e demissão.
- Até 3 anos de casa não é primeiro emprego: inclui quem já trabalhava antes, inclusive em outro cargo público.
- Salário é nominal e não considera o custo de vida do lugar.
- Há vínculos sem remuneração informada, que ficam fora das medianas; onde faltam em mais de 20%, não há resultado ([análise do Rio](docs/analises/salario-faltando.md)).
- O salário por hora depende das horas contratadas, que no caso de professores e médicos variam muito.
- Um ano só (2025).
- Não mede o caminho até passar (tempo de estudo, custo e chance de aprovação), nem a progressão na carreira ou o patrimônio de cada pessoa. O estudo olha quem já entrou.

## O que eu aprendi

Aqui a gente tem uma cultura de que concursado ganha mais e que vale a pena. O que mais me surpreendeu foram os casos em que ele chega perto do CLT, como no Rio de Janeiro: lá, o servidor municipal novo com faculdade ganha quase o mesmo que o privado. E, com alguns anos de casa, o CLT já chega no nível de quem está entrando na prefeitura.

Sobre o Databricks, entendi que os passos são os mesmos que eu já faço no Excel: tratar os dados, procurar o que está estranho, transformar em informação e apresentar num dashboard, como no Power BI. A diferença é que fica tudo na mesma plataforma, organizado em bronze, silver e gold. A interface ainda não é familiar para mim, e quero continuar usando para me acostumar.

Fiz este projeto com ajuda de IA (Claude): eu escolhi o tema e as perguntas e tomei as decisões, e ela escreveu o código. As consultas do bônus eu escrevi no SQL Editor, com ela me ensinando.

## Etapas do projeto

O estudo está concluído. O bônus é uma curiosidade, fora da pergunta principal.

| Fase | Entrega |
|---|---|
| A (concluída, `v1.0`) | RJ, RAIS 2025, pipeline completo e dashboard |
| B (concluída, `v2.0`) | Brasil, RAIS 2025, com quatro perguntas novas ([desenho](docs/superpowers/specs/2026-12-25-rais-concurso-fase-b-design.md), [plano](docs/superpowers/plans/2026-12-25-rais-concurso-fase-b.md)) |
| Bônus (concluído, `v2.2`) | E quem trabalha sem carteira ou por conta própria? Comparação com a PNAD Contínua, do IBGE |

Termos usados no projeto: [glossário](CONTEXT.md).

## Licença

Código sob a licença [MIT](LICENSE). Os dados são públicos, do Ministério do Trabalho e Emprego e do IBGE, e não estão no repositório.
