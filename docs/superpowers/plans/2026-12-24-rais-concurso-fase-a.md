# Plano da fase A: RAIS 2025, Rio de Janeiro

> **Para quem executa:** usar superpowers:executing-plans, tarefa por tarefa. Antes de cada tarefa, explicar o que será feito e esperar o "pode seguir". Ao fim de cada uma, atualizar o README, fazer commit e push.

**Objetivo:** responder, com um dashboard, se o servidor efetivo ganha mais e está há mais tempo no emprego que o celetista privado de mesma escolaridade no RJ.

**Arquitetura:** o PC baixa a RAIS, filtra o RJ e gera Parquet. O Parquet vai para um volume. Um pipeline declarativo gera bronze, silver e gold. Um dashboard AI/BI lê a gold.

**Ferramentas:** Python 3, 7-Zip, PyArrow, DuckDB, pytest, Databricks CLI (perfil `free`), Lakeflow Spark Declarative Pipelines, Declarative Automation Bundle.

**Desenho:** `docs/superpowers/specs/2026-12-24-rais-concurso-design.md`

## Regras do projeto
- Dados ficam em `dados/`, fora do git. Testes usam só linhas inventadas.
- Perfil `free`. Catálogo `rais_concurso`. Recursos começam com `rais_concurso`. Nada no catálogo `workspace`.
- Nome de coluna ou código só entra depois de conferido. O que não der para conferir é trazido ao usuário.
- Os códigos são lidos como texto.

## Espaço no PC (estimativa)
| Item | Tamanho |
|---|---|
| `RAIS_VINC_PUB_MG_ES_RJ.7z` (2025) | 767 MB (conferido no FTP) |
| Parquet do RJ | menos de 1 GB (estimativa) |
| Ambiente Python e 7-Zip | cerca de 0,5 GB (estimativa) |
| Arquivo de 2024, só se a tarefa 6 pedir | 747 MB |

Descompactado, o arquivo do RJ, MG e ES tem 5,0 GB (medido com `7z t`), mas **não é descompactado em disco**: o 7-Zip entrega o texto direto ao Python. Reservar 10 GB (há 219 GB livres em D:).

## Onde as coisas ficam no Databricks
| O quê | Nome |
|---|---|
| Volume | `rais_concurso.bronze.rais_concurso_arquivos` |
| Amostra | `/Volumes/rais_concurso/bronze/rais_concurso_arquivos/amostra/` |
| Arquivo completo | `/Volumes/rais_concurso/bronze/rais_concurso_arquivos/completo/` |
| Tabelas | `bronze.vinculos`, `silver.vinculos`, `gold.indicadores` |
| Pipeline | `rais_concurso_pipeline` |
| Dashboard | `rais_concurso_dashboard` |

## Regras de classificação
Um só arquivo, `src/pipeline/regras.py`, guarda as expressões SQL. Elas rodam no DuckDB (PC) e no Spark (pipeline), para as duas pontas nunca divergirem.

Nomes internos: `municipio`, `tipo_vinculo`, `natureza`, `cbo`, `escolaridade`, `rem_media`, `horas`, `tempo_meses`, `ativo_3112`, `idade`, `vinculo_abandonado`, `categoria`. A ligação com os nomes reais está em `src/ingestao/colunas.py`.

**Vínculos analisados** (tarefas 5, 6, 7 e 9 usam o mesmo filtro):

| Regra | Expressão | O que conta quando falha |
|---|---|---|
| `ATIVO` | `ativo_3112 = '1'` | inativos |
| `NAO_ABANDONADO` | `ativo_3112 <> '1' OR vinculo_abandonado = '0'` | ativos abandonados |

O grupo militar exige CBO e `categoria`; a `categoria` sozinha não faz ninguém militar (decisão de 2026-12-24, depois da tarefa 5: divergência de 10,05%).

**Grupo** (vale a primeira regra que bater):

| Grupo | Regra |
|---|---|
| `militar` | natureza começa com 1, CBO do grupo 0 e categoria 307 ou 314 |
| `militar_nao_confirmado` | natureza começa com 1 e CBO do grupo 0, sem categoria 307 ou 314 |
| `servidor_cedido` | tipo 30 ou 31, natureza começa com 1 e categoria 410 |
| `servidor` | tipo 30 ou 31 e natureza começa com 1 |
| `comissionado` | tipo 35 e natureza começa com 1 |
| `temporario_publico` | tipo 95, 96 ou 97 e natureza começa com 1 |
| `celetista_publico` | celetista e natureza começa com 1, ou é 2011 ou 2038 |
| `celetista_privado` | celetista e natureza começa com 2, 3, 4 ou 5 (fora 2011 e 2038) |
| `outros` | todo o resto, inclusive natureza ignorada |

Celetista: tipos 10, 15, 20, 25, 60, 65, 70, 75.

CBO do grupo 0: `try_cast(trim(cbo) AS INT) BETWEEN 1 AND 99999`. Cobre `21105` e `021105`; vazio, `000000`, `-1`, `0000-1` e `{ñ class}` são "ignorado", não militar.

**Esfera:**

| Esfera | Códigos de natureza |
|---|---|
| `federal` | 1015, 1040, 1074, 1104, 1139, 1163, 1252, 1287, 1317, 1341 |
| `estadual` | 1023, 1058, 1082, 1112, 1147, 1171, 1236, 1260, 1295, 1325 |
| `municipal` | 1031, 1066, 1120, 1155, 1180, 1244, 1279, 1309, 1333 |
| `nao_se_aplica` | grupo `celetista_privado` |
| `nao_classificado` | todo o resto: 1198, 1210, 1228, as estatais (2011, 2038) e códigos desconhecidos |

**Medidas:**
- Os números chegam como texto, com ponto decimal (`.00` é zero): converter com `try_cast(coluna AS DOUBLE)`.
- `salario` = `rem_media` quando maior que zero; senão, vazio. A linha **não** é descartada.
- `salario_hora` = `salario / (horas * 52 / 12)` quando `horas > 0`; senão, vazio.
- `tempo_meses` entra na mediana mesmo sem salário.

## Ano e carga
- Ano e UF são parâmetros. O Parquet ganha a coluna `ano`, que segue até a gold.
- Cada ano tem sua pasta, no PC e no volume: `.../completo/ano=2025/`.
- Bronze, silver e gold são **materialized views** com leitura em lote: trocar a amostra pelo arquivo completo substitui o conteúdo, sem misturar.

## Pontos de parada
| Quando | Condição |
|---|---|
| Tarefa 2 | falta uma coluna, não há código de CBO do grupo 0, ou há duas versões de escolaridade |
| Tarefa 5 | a contagem de ativos não abandonados no RJ difere de 4.871.282, ou CBO grupo 0 e categorias 307/314 divergem em mais de 1% |
| Tarefa 6 | mais de 20% sem salário entre os efetivos de alguma esfera |

## Cuidados que o plano cobre
| Situação | Comportamento esperado | Teste |
|---|---|---|
| CBO sem o zero inicial (`21105`) | continua militar | tarefa 3 |
| CBO vazio, `-1` ou `0000-1` | não vira militar | tarefa 3 |
| Natureza nova ou ignorada | `outros` ou `nao_classificado`, nunca `celetista_privado` | tarefa 3 |
| Zero escrito `.00` e tempo `.9` | salário vazio; tempo 0,9 | tarefa 3 |
| Acento no cabeçalho (codificação errada) | o script falha com mensagem, sem gerar Parquet vazio | tarefa 4 |

---

## Tarefa 1: ambiente e download
**Você vai aprender:** o que é um ambiente virtual e por que cada projeto tem o seu.

**Arquivos:** criar `requirements.txt` (`pyarrow`, `duckdb`, `pytest`); modificar `.gitignore` (acrescentar `.venv/`).

- [ ] Criar `.venv` próprio do projeto e instalar o `requirements.txt`.
- [ ] Usar o 7-Zip já instalado, pelo caminho completo `C:\Program Files\7-Zip\7z.exe` (não está no `PATH`; não instalar de novo).
- [ ] Baixar de `ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2025/` para `dados/brutos/2025/`: `RAIS_VINC_PUB_NI.7z` (209 KB, para ver o cabeçalho) e `RAIS_VINC_PUB_MG_ES_RJ.7z`.

**Deu certo quando:** `pip list` mostra as três bibliotecas; `& "C:\Program Files\7-Zip\7z.exe" t` responde "Everything is Ok" nos dois arquivos; o tamanho do arquivo do RJ é 766.814.132 bytes; `git status` não mostra nada de `dados/`.

## Tarefa 2: conferir o cabeçalho real
**Você vai aprender:** como inspecionar um arquivo grande sem abri-lo inteiro, e o que são separador e codificação.

**Arquivos:** criar `src/ingestao/colunas.py` com `COLUNAS: dict[str, str]` (nome interno → nome real), `SEPARADOR`, `CODIFICACAO` e `DECIMAL`.

- [ ] Ler o índice com `7z l` (tamanho descompactado) e as primeiras linhas com `7z e -so`, sempre pelo caminho completo.
- [ ] Anotar os nomes reais das dez colunas, o separador, a codificação e o separador decimal.
- [ ] Procurar também colunas de vínculo abandonado, de escolaridade tratada, de CBO tratada e de categoria do trabalhador.
- [ ] No arquivo do RJ, contar os códigos de CBO do grupo 0 e anotar como vêm escritos. Se existir coluna de vínculo abandonado, incluí-la na coleta.

**Deu certo quando:** cada nome interno aponta para uma coluna que existe no cabeçalho, e há vínculos de CBO grupo 0. **Parar** se não.

## Tarefa 3: regras de classificação
**Você vai aprender:** teste automatizado, ou seja, como provar que a regra faz o que você decidiu antes de usá-la nos dados.

**Arquivos:** criar `src/pipeline/regras.py` e `tests/test_regras.py`.

**Entrega:** constantes `GRUPO`, `ESFERA`, `SALARIO`, `SALARIO_HORA`, `TEMPO_MESES`, `ESCOLARIDADE`, `ATIVO`, `NAO_ABANDONADO` (expressões SQL em `str`, usando os nomes internos; `ESFERA` usa a coluna `grupo`) e `GOLD` (a consulta de agregação da tarefa 7).

- [ ] Escrever os testes com DuckDB e linhas inventadas, um caso por linha das tabelas acima. Obrigatórios:
  - tipo 30, natureza 1244, CBO `225125` → `servidor`, `municipal`
  - tipo 30, natureza 1023, CBO `21105` → `militar`, `estadual`
  - tipo 30, natureza 1023, CBO vazio, `-1` e `0000-1` → `servidor`
  - tipo 10, natureza 2038 → `celetista_publico`, `nao_classificado`
  - tipo 10, natureza 2062 → `celetista_privado`, `nao_se_aplica`
  - tipo 10, natureza 1210 → `celetista_publico`, `nao_classificado`
  - tipo 10, natureza `-1` → `outros`
  - `rem_media` `'.00'` → `salario` vazio
  - `rem_media` `'4400.00'` e `horas` `'40'` → `salario_hora` 25,38 (duas casas)
  - `tempo_meses` `'12.5'` → 12.5
  - ativo abandonado falha só em `NAO_ABANDONADO`; inativo falha só em `ATIVO`
- [ ] Rodar e ver falhar; escrever as expressões; rodar e ver passar.

**Deu certo quando:** `pytest tests/test_regras.py` passa.

## Tarefa 4: filtro no PC, com poucas linhas
**Você vai aprender:** o formato Parquet e por que ler em blocos em vez de carregar tudo na memória.

**Arquivos:** criar `src/ingestao/filtrar.py`, `src/ingestao/silver_local.py` (visões `classificada` e `silver` no DuckDB, usadas nas tarefas 5, 6 e 7) e `tests/test_filtrar.py`.

**Entrega:** o caminho do 7-Zip vem da variável de ambiente `SEVENZIP`, com padrão `C:\Program Files\7-Zip\7z.exe`. `filtrar(origem: BinaryIO, destino: Path, ano: int, uf: str = "33", limite: int | None = None) -> int` (devolve as linhas gravadas) e um comando `python src/ingestao/filtrar.py --ano 2025 --uf 33 [--limite N]`.

Filtra **só** UF (`municipio` começa com o código) e colunas. Grava tudo como texto, com os nomes internos.

- [ ] Testes com um CSV inventado em memória: mantém só municípios 33; grava só as colunas de `COLUNAS`; preserva o zero inicial da CBO; grava a coluna `ano`; lança erro se faltar uma coluna ou se nenhuma linha passar.
- [ ] Rodar com `--limite 1000` no arquivo real e aplicar as regras com DuckDB.

**Deu certo quando:** `pytest` passa e a amostra de 1.000 linhas aparece classificada em grupos, sem coluna vazia inteira.

## Tarefa 5: arquivo completo no PC e conferência oficial
**Você vai aprender:** reconciliação, ou seja, conferir o seu número contra uma fonte oficial antes de confiar nele.

- [ ] Rodar o filtro sem limite, gravando em `dados/parquet/completo/ano=2025/`.
- [ ] Contar os vínculos que passam em `ATIVO` e `NAO_ABANDONADO` e comparar com **4.871.282** (Tabela 2 oficial da RAIS 2025).
- [ ] Entre os analisados, cruzar CBO grupo 0 com as categorias 307 e 314: mostrar quantos concordam (os dois) e quantos divergem (só um). Divergência = só um ÷ (pelo menos um). **Parar** se passar de 1%.

**Deu certo quando:** os números são iguais. Se forem diferentes, **parar**, explicar a diferença (candidato: município ignorado) e só então seguir.

## Tarefa 6: salário faltando (antes de gastar cota)
**Você vai aprender:** como dado ausente pode enviesar um resultado.

**Arquivos:** criar `src/ingestao/sem_salario.py`; registrar o resultado em `docs/analises/salario-faltando.md` (só percentuais e contagens).

- [ ] Entre os analisados (`ATIVO` e `NAO_ABANDONADO`), calcular o percentual sem salário por grupo e esfera.

**Deu certo quando:** a tabela está no documento e todo efetivo de cada esfera tem no máximo 20% sem salário. Acima disso, **parar** e mostrar; se o usuário quiser, baixar 2024, conferir o cabeçalho dele e comparar.

## Tarefa 7: amostra no Databricks, bronze → silver → gold
**Você vai aprender:** volume, pipeline declarativo, regras de qualidade e bundle.

**Arquivos:** criar `databricks.yml`, `resources/rais_concurso_pipeline.yml`, `src/pipeline/bronze.py`, `silver.py`, `gold.py`, `src/setup/02_volume.sql`, `src/ingestao/amostra.py`, `src/ingestao/conferir.py`.

Antes de escrever o código, carregar as skills databricks-dabs e databricks-pipelines.

Feita em quatro etapas, com parada em cada uma. Antes: explicar o conceito. Depois: dizer onde clicar no Databricks para ver o resultado, e esperar o "pode seguir".

| Etapa | Entrega | Deu certo quando |
|---|---|---|
| 7a | amostra (`amostra.py`), volume (`02_volume.sql`) e envio | o arquivo aparece no volume, com o mesmo tamanho do PC |
| 7b | bundle, pipeline e `bronze.py` | linhas da bronze = linhas da amostra |
| 7c | `silver.py` e regras de qualidade | bronze − silver = inativos + abandonados, cada um igual ao PC |
| 7d | `gold.py` e `conferir.py` | contagens, `pct_sem_salario` e medianas iguais entre PC e Databricks |

- [ ] Gerar a amostra com até 200 analisados, 20 inativos e 20 abandonados por grupo e esfera.
- [ ] Criar o volume e enviar a amostra para `amostra/ano=2025/` com `databricks fs cp`.
- [ ] `bronze.vinculos`: o Parquet como chegou. A pasta de origem é parâmetro do pipeline.
- [ ] `silver.vinculos`: duas regras `expect_or_drop`, `ATIVO` e `NAO_ABANDONADO`, para o pipeline contar quantos saíram por cada motivo; tipos convertidos, escolaridade traduzida, colunas `grupo`, `esfera`, `salario`, `salario_hora`. Regras de qualidade que **contam sem descartar**: salário vazio, grupo `outros`, esfera `nao_classificado`, escolaridade ignorada.
- [ ] `gold.indicadores`: `GROUPING SETS` em quatro níveis: `ano, grupo, escolaridade, esfera`; `ano, grupo, escolaridade`; `ano, grupo, esfera`; `ano, grupo`. A coluna agregada vale `todas` (marcada com `GROUPING()`, para não confundir com valor vazio). Medidas: `vinculos`, `com_salario`, `pct_sem_salario` e medianas exatas (`median`) de `salario`, `salario_hora` e `tempo_meses`. A consulta fica em `regras.py`, como `GOLD`, e é a mesma no PC e no Spark.
- [ ] No bundle, não usar o modo `development` (ele põe um prefixo nos nomes): os recursos devem começar com `rais_concurso`.
- [ ] `databricks bundle validate`, `deploy` e `run`, com `--profile free`.

**Deu certo quando:** o pipeline termina sem erro; linhas da bronze = linhas enviadas; bronze − silver = inativos + abandonados da amostra, e cada motivo bate com o PC; a soma de `vinculos` com `esfera = 'todas'` e `escolaridade = 'todas'` = linhas da silver; os grupos `militar`, `militar_nao_confirmado`, `servidor` e `servidor_cedido` aparecem separados; `conferir.py` mostra que, em cada recorte da gold, as contagens são iguais e as três medianas exatas coincidem (até 2 casas) entre o DuckDB no PC e o Databricks, sobre a mesma amostra. Nada de `percentile_approx` ou `approx_quantile`.

## Tarefa 9: arquivo completo no Databricks (antes da tarefa 8)
Ordem trocada em 2026-12-24: as medianas da amostra não servem para decidir os gráficos.

**Você vai aprender:** como trocar a amostra pelo dado real sem mudar o código, e acompanhar a cota.

- [ ] Enviar o Parquet completo para `completo/ano=2025/`, mudar o parâmetro de origem e rodar o pipeline uma vez. O comentário de `gold.indicadores` sai da pasta de origem e deve perder o aviso de amostra.
- [ ] Fazer o `conferir.py` comparar com o arquivo completo do PC.
- [ ] Anotar o consumo em `system.billing.usage` antes e depois.

**Deu certo quando:** linhas na silver = 4.871.282 (ou a diferença já explicada na tarefa 5) e os descartes por motivo batem com o PC; os percentuais sem salário batem com a tarefa 6 (seção 6 do documento, já sem os cedidos); `conferir.py` mostra contagens iguais e medianas exatas de salário, salário por hora e tempo coincidentes (até 2 casas) entre o PC e o Databricks.

## Tarefa 8: dashboard (depois da tarefa 9)
**Você vai aprender:** como um dashboard AI/BI lê a camada gold.

**Arquivos:** criar `src/dashboard/rais_concurso.lvdash.json` e `resources/rais_concurso_dashboard.yml`. Usar a skill databricks-aibi-dashboards.

- [x] Testar cada consulta no warehouse antes de montar o painel. Toda consulta filtra um `tempo_casa` (`todos` ou `ate_36_meses`): um contém o outro e nunca se somam.
- [x] Topo: a diferença geral (`escolaridade = 'todas'`) entre as medianas de salário de servidor e celetista privado e, ao lado, a diferença com a mesma escolaridade. Abaixo: por esfera; salário por hora (retirado no rascunho aprovado em 2026-12-25); tempo de emprego. Contagem de vínculos visível em todos. Recorte com `com_salario < 100` marcado como "poucos dados"; Recorte com `pct_sem_salario > 20` marcado como "muito salário faltando". Uma diferença herda as marcas se um dos dois lados as tiver. Aviso de limitações.

**Deu certo quando:** o dashboard publicado abre, os números batem com uma consulta direta na gold e todo recorte com menos de 100 vínculos com salário aparece marcado.

## Tarefa 10: respostas e README
**Você vai aprender:** a apresentar um resultado com os limites dele.

- [x] Responder as três perguntas no README, com o número de vínculos de cada grupo e a imagem do dashboard (espaço pronto; falta o arquivo `docs/imagens/dashboard.png`).
- [x] Escrever "Como rodar" do download ao dashboard.

**Deu certo quando:** seguindo só o README num clone novo, os comandos levam ao mesmo resultado local, e as três respostas estão escritas.

## Fontes
- Microdados 2025: ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2025/
- Dicionário (pasta `vínculos`): ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/Layouts/
- Nota técnica, tabelas e sumário: https://www.gov.br/trabalho-e-emprego/pt-br/acesso-a-informacao/acoes-e-programas/programas-projetos-acoes-obras-e-atividades/estatisticas-trabalho/rais/rais-2025/rais-2025
- Natureza jurídica: conferida no PDF oficial da CONCLA 2021, com ajuda do Claude, em 2026-12-24: https://concla.ibge.gov.br/images/concla/documentacao/CONCLA-TNJ2021-EstruturaDetalhada.pdf

**Não confirmado:** se 2025 é chamado oficialmente de "definitivo"; se a coluna de escolaridade do arquivo é a original ou a tratada.
