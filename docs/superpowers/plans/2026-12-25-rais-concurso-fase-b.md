# Plano da fase B: Brasil, RAIS 2025

> **Para quem executa:** usar superpowers:executing-plans, uma tarefa por vez. Antes de cada tarefa, explicar o que será feito e esperar o "pode seguir". Teste primeiro, ver falhar, implementar, ver passar. Ao fim de cada tarefa, atualizar o README, commit (arquivos pelo nome) e push.

**Objetivo:** responder B1 a B4 para o Brasil sem mudar nenhum número do Rio.

**Arquitetura:** o PC baixa os arquivos por região e grava um Parquet por UF. Todas as regras e consultas são SQL que roda igual no DuckDB e no Spark. Tudo é calculado e conferido no PC; só depois sobe, em três degraus.

**Ferramentas:** as da fase A. Nenhuma dependência nova.

**Desenho:** `docs/superpowers/specs/2026-12-25-rais-concurso-fase-b-design.md`

## Regras que valem para todas as tarefas
- Perfil `free`, catálogo `rais_concurso`, nada no `workspace`. Dados em `dados/`, fora do git.
- Testes só com linhas inventadas. Código ou nome de coluna só depois de conferido no dicionário.
- Um passo que falha para os seguintes, com a mensagem à vista (`set -eo pipefail`, sem `| tail` depois de comando que grava).
- `bundle deploy` sem `--force`. Pipeline: uma execução; se falhar, não repetir.
- O painel da fase A não muda de número: `conferir_dashboard.py` sem divergência depois de toda tarefa que toque `regras.py` ou o painel.

## O que pode dar errado sem um teste pegar
1. Carga do Brasil mudando os números do Rio.
2. Código 11 trocado com 21 (inverte a B3).
3. Município da RAIS sem par no IBGE, sumindo de uma faixa em silêncio.
4. Gold marcada como "AMOSTRA" porque a pasta de origem mudou de nome.
5. Estado ou sede distorcendo a faixa de população dos servidores estaduais e federais.

---

## Parte 1: no PC, sem gastar cota

### 1. A gold do Rio filtra a UF 33
**Arquivos:** `src/pipeline/regras.py` (`GOLD`), `tests/test_regras.py`.
- Teste: `test_gold_ignora_vinculo_de_outra_uf` (um município 355030 não muda nenhuma linha). Os testes atuais da gold ganham `municipio` nas linhas inventadas.
- Implementar `WHERE municipio LIKE '33%'` nas duas metades da subconsulta de `GOLD`.
- **Conferir:** gravar a gold do PC antes e depois; 683 linhas idênticas.

### 2. Colunas novas
**Arquivos:** `src/ingestao/colunas.py`, `tests/test_filtrar.py`.
- Acrescentar: `motivo` = "Motivo Desligamento - Código", `mes_admissao` = "Mês Admissão - Código", `mes_desligamento` = "Mês Desligamento - Código", `tipo_admissao` = "Tipo Admissão Trabalhador - Código", `sexo` = "Sexo - Código", `raca` = "Raça Cor - Código".
- Nos testes, a coluna indesejada deixa de ser `Sexo - Código` e passa a ser outra do cabeçalho.
- **Conferir:** reprocessar o RJ; `conferencia.py` dá 4.871.282 e as 683 linhas da tarefa 1 continuam idênticas.

### 3. Um Parquet por UF
**Arquivos:** `src/ingestao/filtrar.py`, `tests/test_filtrar.py`.
- Produz: `separar_por_uf(origem, pasta, ano, regiao) -> dict[str, int]`, gravando `dados/parquet/brasil/ano=2025/vinculos_<uf>_<REGIAO>.parquet`, inclusive `99`.
- Comando novo: `filtrar.py --ano 2025 --regiao SUL` (nome do arquivo no FTP). `--uf 33`, usado no README, continua funcionando.
- Testes: cada linha vai para a sua UF; município 99 vira arquivo próprio; falha no meio não deixa arquivo parcial.

### 4. Baixar o Brasil
**Arquivos:** nenhum no git.
- Espaço: 3,8 GB compactados e cerca de 2 GB em Parquet (há 217 GB livres em D:).
- Baixar SP, SUL, NORDESTE, CENTRO_OESTE e NORTE (`curl.exe`), `7z t` em cada um; `MG_ES_RJ` e `NI` já estão no PC. Um por vez, filtrando em seguida.

### 5. Conferir o total por UF
**Arquivos:** `src/ingestao/conferir_uf.py`, `tests/test_conferir_uf.py`.
- Esperado (Tabela 5 do sumário executivo; conferir olhando o PDF, porque a extração de texto desalinha nomes):

| UF | Vínculos | UF | Vínculos | UF | Vínculos |
|---|---|---|---|---|---|
| 11 RO | 432.740 | 23 CE | 2.044.831 | 33 RJ | 4.871.282 |
| 12 AC | 192.323 | 24 RN | 740.730 | 35 SP | 16.158.390 |
| 13 AM | 887.843 | 25 PB | 906.586 | 41 PR | 3.806.237 |
| 14 RR | 158.562 | 26 PE | 2.070.688 | 42 SC | 2.920.910 |
| 15 PA | 1.575.756 | 27 AL | 710.386 | 43 RS | 3.326.988 |
| 16 AP | 184.387 | 28 SE | 505.020 | 50 MS | 851.193 |
| 17 TO | 437.580 | 29 BA | 3.005.986 | 51 MT | 1.255.349 |
| 21 MA | 1.064.538 | 31 MG | 6.256.666 | 52 GO | 1.986.268 |
| 22 PI | 637.549 | 32 ES | 1.127.414 | 53 DF | 1.851.678 |

- `NI` = 3.065; soma geral = 59.970.945. Sai com erro se algo diferir.
- Dois modos: sobre os Parquet do PC e sobre a silver do Databricks (usado na tarefa 18).

⛔ **PARADA 1:** qualquer UF ou o `NI` diferente. Parar e explicar.

### 6. População dos municípios
**Arquivos:** `src/ingestao/populacao.py`, `tests/test_populacao.py`.
- Baixar `estimativa_dou_2025.ods` (arquivo de 01/09/2025) e ler com `zipfile`, sem dependência nova.
- Produz `dados/parquet/dimensoes/dim_municipio.parquet` (no volume, vai para uma pasta própria `dimensoes/`, **fora** de `rais.origem`, que a bronze lê inteira): `municipio` (6 primeiros dígitos), `uf`, `regiao`, `nome`, `populacao`, `faixa`.
- Testes: limites das faixas (20.000 e 20.001; 100.000; 500.000); número com nota de rodapé; código de 7 dígitos virando 6.
- **Conferir:** todo município da RAIS, menos 99, existe no IBGE, e os 6 dígitos não repetem. Listar o que sobrar.

### 7. Medições antes de calcular
**Arquivos:** `src/ingestao/medir_brasil.py` → `docs/analises/fase-b-medicoes.md`.
- Por UF e esfera: salário faltando; militares e cedidos (as contas da fase A); peso do CLT de prefeitura (CLT / (CLT + efetivos)); parte em 411005.

⛔ **PARADA 2:** mais de 20% sem salário entre servidores municipais em mais de 5 estados; ou mais de 30% em ocupação genérica; ou militares/cedidos com comportamento muito diferente do RJ. Mostrar antes de seguir.

### 8. Regras novas
**Arquivos:** `src/pipeline/regras.py`, `tests/test_regras_b.py`.
- Produz: `MOTIVO_GRUPO` (CASE com os grupos do desenho; código fora da tabela vira `desconhecido`), `COMECOU_ANO` (mês de admissão 0), `PRAZO_INDETERMINADO` (CLT: tipos 10, 15, 20, 25; estatutários 30 e 31 **entram**, senão a comparação fica sem servidor; fora dela só o CLT por prazo determinado, 60 a 75), `PROFISSAO` e `ESCOLARIDADE_DA_PROFISSAO` (tabela do desenho), `FAIXA_POPULACAO`.
- Testes: cada código de 00 a 90 cai no seu grupo, com `11` em "mandado embora" e `21` em "pediu"; `65` sozinho; `322230` fora de técnico de enfermagem; `411005` fora de assistente.
- `comentario_gold` passa a reconhecer a pasta `/brasil` como completa (teste junto).
- `GRUPO`: categoria 307/314 sem CBO militar em órgão público vira `militar_nao_confirmado`. Contar quantos mudam e conferir as 683 linhas do Rio.

### 9. Estrela
**Arquivos:** `src/pipeline/perguntas.py` (só SQL), `tests/test_perguntas.py`.
- Produz: `FATO_VINCULOS` (silver + profissão e faixa), `FATO_DESLIGAMENTOS` (só quem atende `COMECOU_ANO`; contagem por UF, município, grupo, esfera, escolaridade, contrato, faixa de `tempo_casa_1jan` (não os meses), motivo, `mes_desligamento` e abandonado, **sobre a bronze classificada**, antes do filtro de ativos), `DIM_OCUPACAO`, `DIM_ESCOLARIDADE`, `DIM_GRUPO`.
- Testes: demitido (inativo) aparece nos desligamentos e não nos vínculos; chave sem dimensão vira "não informado".

### 10. B1, municipal por estado
**Arquivos:** `perguntas.py` (`B1_ESTADOS`), `tests/test_perguntas.py`.
- Saída: `uf, escolaridade, tempo_casa, salario_servidor, salario_privado, diferenca, resultado, salario_com_clt, diferenca_com_clt, peso_clt, marcado_clt, marcado_salario, vinculos_servidor, vinculos_privado, poucos_dados` (menos de 100 salários), `salario_privado_ajustado, diferenca_ajustada, cobertura, resultado_direto, resultado_ajustado, motivo`.
- `resultado`: `salario_faltando` (tem precedência), `depende` (resultados diferentes ou cobertura abaixo de 90%; `motivo` diz qual), `ganha`, `empata` ou `perde`.
- Testes: +3% e +8% (mesmo sinal) dá `depende`; os cinco valores de `resultado` somam 26 em cada escolaridade e tempo de casa.
- Ajustada: o privado de cada estado pesa pela faixa de população do servidor municipal dali, com a mesma mediana ponderada da tarefa 11 (a função de peso é uma só).
- Testes da ajustada: estado inventado com duas faixas em que o resultado **muda**; distribuições iguais dão ajustada igual à direta; faixa sem privado baixa a `cobertura` e marca abaixo de 90%.
- `poucos salários` (menos de 100 em um lado) é `depende`, com o motivo. SP sempre aparece também com o CLT somado, com o resultado dessa conta.
- Testes: empate em -5% e +5%; DF ausente; `marcado_salario` acima de 20%; `marcado_clt` acima de 30% com a diferença alternativa diferente da principal.

### 11. B2, profissões, com o privado ajustado
**Arquivos:** `perguntas.py` (`B2_PROFISSOES`), `tests/test_perguntas.py`.
- Saída: `profissao, esfera, medida (mensal|hora), salario_servidor, salario_privado, diferenca, salario_privado_ajustado, diferenca_ajustada, cobertura, resultado_direto, resultado_ajustado, resultado, motivo, vinculos_servidor, vinculos_privado, marcado_salario` (mais de 20% sem salário). `resultado` segue a regra da tarefa 10 (a função é uma só).
- Ajustada: contam só os vínculos **com valor naquela medida** (mensal e hora em separado), nos dois lados. Cada privado pesa (parte do servidor na célula UF x faixa) / (privados na célula).
- Mediana ponderada: média entre o menor salário com peso acumulado >= 0,5 - 1e-9 e o menor com peso acumulado > 0,5 + 1e-9. Assim, com pesos iguais, dá o mesmo que `median()`, e DuckDB e Spark escolhem as mesmas linhas.
- Teste: distribuições idênticas, ajustada igual à direta.
- Testes: um caso inventado em que o resultado **muda** ao ajustar; célula sem privado baixa a `cobertura`; 99 vínculos não aparece e 100 aparece; total das esferas com `esfera = 'todas'`.

- Federal: variante com e sem DF (`abrangencia`); se o resultado final difere, o federal vira `depende` ("muda sem o DF").

### 12. B3, quem é mandado embora
**Arquivos:** `perguntas.py` (`B3_DESLIGAMENTOS`), `tests/test_perguntas.py`, `docs/analises/fase-b-queimados.md`.
- `tempo_casa_1jan` = `tempo_meses` menos (`mes_desligamento`, ou 12 se ficou); de -1 até 0 vira 0; abaixo de -1 ou sem valor é `nao_informado`. Faixa: `ate_36`, `mais_de_36`, `nao_informado`.
- Testes do tempo de casa: saiu em junho com 40 meses dá 34 (entra em até 36); ficou com 48 dá 36 (entra); ficou com 49 (não entra); -1 vira 0; -1,1 é não informado, conta em todos e fica fora de até 36; privado por prazo determinado fora do principal; ordem que se inverte entre os recém-chegados deixa `vale_nos_recem_chegados` falso.
- Saída: `tempo_casa, vale_nos_recem_chegados, grupo, esfera, escolaridade, contrato, variante (principal|com_abandonados|sem_picos), grupo_motivo, saidas, comecaram`.
- Testes: a soma dos grupos é igual a `comecaram`; variantes mudam como esperado.
- Variante `sem_df` (DF fora dos dois lados); se a ordem entre privado e federal mudar sem o DF, o federal é "depende da comparação".
- **Queimados:** olhar os 1.181 (natureza, tipo de vínculo, tipo de admissão, tempo de emprego, e se há readmissões no mesmo órgão). Escrever o que se sabe e o que não, com o resultado com e sem eles.
- `sem_picos` tira os pares município e mês com mais de 100 servidores no código 11 **e** mais de 5% dos servidores do município; listar todos.

⛔ **PARADA 3:** código `desconhecido`, ou soma que não fecha.

### 13. B4, tamanho da cidade
**Arquivos:** `perguntas.py` (`B4_CIDADES`), `tests/test_perguntas.py`.
- Saída: `faixa, escolaridade, salario_servidor, salario_privado, diferenca, diferenca_ajustada, cobertura, resultado_direto, resultado_ajustado, resultado, motivo, parte_efetivos, parte_comissionados, parte_temporarios, parte_clt, vinculos_servidor, vinculos_privado, poucos_dados, marcado_salario`.
- Ajustada só por UF dentro da faixa.

### 14. Rodar tudo no PC e ler os resultados
**Arquivos:** `src/ingestao/resultados_b.py` → `docs/analises/fase-b-resultados.md`.
- Inclui: as duas diferenças do RJ na B1 (direta e ajustada) ao lado do -2% da fase A, dizendo se ele se mantém (a página do Rio não muda sem perguntar); resultado direto e ajustado, com marcas; B3 em todos e até 36 meses; alternativa do CLT de prefeitura; com e sem abandonados; com e sem picos; número de vínculos em cada recorte.

⛔ **PARADA 4:** você lê os resultados. Nada sobe antes do seu ok.

---

### 14b. Robustez depois da Parada 4
- [x] Terceira conta (lugar e idade) na B1, B2 e B0; tabela `b0_brasil`; horas e marca de muito horista na B2; nota do Rio no README e no painel.
- [x] Portão: 22 dos 23 estados do superior continuam ganhando com a idade (o AM vira empate, +1,6%).
- [ ] Na tarefa 15, `conferir_b.py` compara também a `b0_brasil` e confere que o Rio (superior, até 36) arredonda para +8% com cidade e idade e +12% só com a cidade, os números escritos no painel e no README.
- [ ] A Parada 6 acontece sempre, mesmo com tudo certo.

## Parte 2: no Databricks, em degraus

### 15. Pipeline e conferência
**Arquivos:** `src/ingestao/conferir.py`, `src/ingestao/silver_local.py`, `src/pipeline/estrela.py`, `src/pipeline/respostas.py`, `resources/rais_concurso_pipeline.yml` (`rais.origem` → `.../brasil`), `src/ingestao/conferir_b.py`, `tests/test_conferir.py`, `README.md` (comandos de envio).
- `conferir.py` passa a ler exatamente os arquivos de UF carregados no degrau, e compara o total da gold com a silver **filtrada na UF 33**. Sem isso ele falha no degrau 2.
- `conferir_b.py` compara `fato_*` (contagens por UF) e `b1` a `b4` linha a linha com o PC.
- **Conferir:** `pytest` e `bundle validate --strict`. Antes do degrau 1, ler os limites atuais do Free Edition e anotar.

### 16. Degrau 1: só o RJ
- Enviar `vinculos_33` e `dim_municipio`; deploy; uma execução.
- **Conferir:** `conferir.py` (683 idênticas), `conferir_dashboard.py`, `conferir_b.py`.

⛔ **PARADA 5:** qualquer número do Rio diferente.

### 17. Degrau 2: RJ mais o Norte
- Enviar as 7 UFs do Norte; uma execução; anotar duração e consumo.
- **Conferir:** os três conferidores.

⛔ **PARADA 6:** falha, cota, ou tempo que indique que o Brasil não cabe (nesse caso, decidir sobre calcular por região).

### 18. Degrau 3: Brasil
- Enviar o resto, inclusive `99`; uma execução.
- **Conferir:** `conferir_uf.py` contra o Databricks e os três conferidores.

⛔ **PARADA 7:** falha ou divergência. Não repetir.

---

### Antes do degrau 1 (anotado em 2026-12-25)
- **Free Edition** ([limites](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations), página de 23/12/2026): sem número de cota publicado, vale a política de uso justo; ao estourar, o computador é desligado pelo resto do dia (em casos extremos, do mês), sem apagar dados. Um pipeline ativo por tipo, um SQL warehouse 2X-Small, até 5 tarefas de job simultâneas.
- **Consumo antes da carga** (`system.billing.usage`, dia 2026-12-25 em UTC, em DBU): pipeline 0,97; SQL 12,84; armazenamento 0,42; otimização preditiva 0,13.
- As 10 consultas novas deram o mesmo resultado no SQL warehouse e no DuckDB, com linhas inventadas.

### Resultado dos degraus 1 e 2 (2026-12-25)
| Degrau | UFs | Linhas na bronze | Analisados | Pipeline | Conferidores |
|---|---|---|---|---|---|
| 1 | RJ | 6.897.057 | 4.871.282 | 2 min 43 s | sem divergência (683 linhas idênticas) |
| 2 | RJ e Norte | 12.542.094 | 8.740.473 | 4 min 15 s | sem divergência |

Uma execução em cada degrau, sem falha nem aviso de cota. Antes de cada carga real houve só a atualização de validação do degrau 1, que não processa dados. O consumo em `system.billing.usage` chega com horas de atraso: o gasto dos degraus ainda não aparece.

⛔ **Parada 6:** aqui, mesmo com tudo certo (pedido em 2026-12-25). O degrau 3 espera o "pode seguir".

## Parte 3: painel e fechamento

### 19. Textos das páginas
- Rascunho em texto de cada página nova: título, o número principal, o que entra em "Como ler".

⛔ **PARADA 8:** você aprova os textos antes de qualquer gráfico.

### 20. Páginas, uma por tarefa
**Arquivos:** `src/dashboard/rais_concurso.lvdash.json`, `tests/test_dashboard.py`, `src/ingestao/conferir_dashboard.py`.
- 20a Estados (testar primeiro se o mapa esconde a legenda; se não, barras). 20b Profissões (sem recorte marcado em título). 20c Quem é mandado embora. 20d Cidades. 20e Como ler, por último.
- Cada uma: testes, conferência com a gold, publicar, você olha a tela.

### 21. README e critérios de pronto
- As quatro respostas com o número de vínculos; "como rodar" do download ao painel; teste em clone novo até o resultado local.

## 18a. Medianas mais leves (antes do degrau 3)

Linhas iguais (recorte, UF, faixa de população, idade e salário) viram uma linha com a contagem, e a conta com idade sai na mesma passada. Resultado idêntico, linha a linha, às tabelas anteriores do PC (Brasil):

| Tabela | Antes | Depois |
|---|---|---|
| b0_brasil | 506 s | 194 s |
| b1_estados | 1.098 s | 439 s |
| b2_profissoes | 1.870 s | 464 s |
| b4_cidades | 179 s | 116 s |

## Degrau 3: Brasil inteiro (feito em 2026-12-25)

Uma execução, sem repetição automática: 16 minutos. `conferir_uf.py databricks`, `conferir.py brasil`, `conferir_dashboard.py` e `conferir_b.py` sem nenhuma divergência; 59.970.945 vínculos analisados, iguais à Tabela 5. Nenhum aviso de cota.

## Fase B concluída (2026-12-25)

Tarefas 1 a 21 feitas; as nove abas do painel foram aprovadas na tela. O teste em clone novo da tarefa 21 foi reduzido por decisão do usuário: instalação, testes e `databricks bundle validate`, sem baixar a RAIS de novo e sem rodar o pipeline. Ao fim da tarefa 21, sem tag e com o repositório privado.

Última etapa: análise por tempo de casa só no PC ([tempo-de-casa.md](../../analises/tempo-de-casa.md), sem Databricks e sem painel), seção no README, texto de "O que eu aprendi" escrito pelo usuário e tag `v2.0`. O repositório continua privado.
