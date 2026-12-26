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

| Posição | Mil pessoas, aqui | Mil pessoas, IBGE | CV, aqui | CV, IBGE |
| --- | ---: | ---: | ---: | ---: |
| Total de ocupados | 102.998,2 | 102.998 | 0,21% | 0,2% |
| Privado com carteira | 39.408,6 | 39.409 | 0,55% | 0,5% |
| Privado sem carteira | 13.565,3 | 13.565 | 0,93% | 0,9% |
| Doméstico com carteira | 1.371,1 | 1.371 | 2,81% | 2,8% |
| Doméstico sem carteira | 4.198,7 | 4.199 | 1,44% | 1,4% |
| Público com carteira | 1.618,9 | 1.619 | 2,45% | 2,4% |
| Público sem carteira | 3.383,3 | 3.383 | 1,75% | 1,7% |
| Militar e estatutário | 8.002,0 | 8.002 | 1,18% | 1,2% |
| Empregador | 4.151,8 | 4.152 | 2,09% | 2,1% |
| Conta própria | 26.108,9 | 26.109 | 0,63% | 0,6% |
| Conta própria com CNPJ | 7.143,2 | 7.143 | 1,40% | 1,4% |
| Conta própria sem CNPJ | 18.965,7 | 18.966 | 0,77% | 0,8% |
| Familiar auxiliar | 1.189,6 | 1.190 | 2,60% | 2,6% |

CV é o coeficiente de variação: a margem de erro em relação ao tamanho do número. As pessoas e os CVs batem no arredondamento. A divisão por CNPJ vem da tabela 6320 do SIDRA; o resto, da 4097.

## Quem fica de fora

| Categoria | Entrevistados | Mil pessoas |
| --- | ---: | ---: |
| Trabalhador doméstico | 13.351 | 5.569,8 |
| Público não estatutário | 12.704 | 5.002,2 |
| Empregador | 9.451 | 4.151,8 |
| Familiar auxiliar | 4.370 | 1.189,6 |
| Militar | 1.721 | 807,2 |
| **Total fora** | 41.597 | 16.720,7 |

Os cinco grupos somam 183.384 entrevistados e 86.277,6 mil pessoas. Cada ocupado cai em uma só categoria.

## Resultados

Medianas ponderadas, com margem de erro de 95%. O asterisco marca margem zero.

| Grupo | Escolaridade | Entrevistados | Mil pessoas | Soma do peso inteiro | Sem renda | Renda por mês (R$) | Horas por semana | Renda por hora (R$) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Servidor estatutário | Total | 16.981 | 7.194,7 | 7.194.727 | 0,00% | 4.500 ± 350 | 40* | 28,85 ± 0,29 |
| Servidor estatutário | Médio completo | 3.582 | 1.536,5 | 1.536.463 | 0,00% | 2.700 ± 190 | 40* | 16,15 ± 1,02 |
| Servidor estatutário | Superior completo | 11.568 | 4.929,4 | 4.929.361 | 0,00% | 5.230 ± 364 | 40* | 34,62* |
| CLT privado | Total | 74.218 | 39.408,6 | 39.408.421 | 0,00% | 2.300* | 44* | 12,69 ± 0,10 |
| CLT privado | Médio completo | 32.849 | 17.906,2 | 17.906.141 | 0,00% | 2.000* | 44* | 11,54 ± 0,05 |
| CLT privado | Superior completo | 15.948 | 9.265,4 | 9.265.292 | 0,00% | 4.000* | 40* | 23,08 ± 0,24 |
| Sem carteira privado | Total | 30.822 | 13.565,3 | 13.565.272 | 0,43% | 1.518* | 40* | 9,23 ± 0,02 |
| Sem carteira privado | Médio completo | 9.548 | 4.502,3 | 4.502.334 | 0,31% | 1.518* | 40* | 8,76 ± 0,13 |
| Sem carteira privado | Superior completo | 4.046 | 2.135,5 | 2.135.521 | 0,31% | 4.000 ± 234 | 40* | 26,22 ± 1,61 |
| Conta própria com CNPJ | Total | 13.722 | 7.143,2 | 7.143.246 | 0,00% | 3.500 ± 331 | 40* | 19,23 ± 0,72 |
| Conta própria com CNPJ | Médio completo | 4.880 | 2.572,4 | 2.572.443 | 0,00% | 3.000* | 44 ± 2,8 | 17,31 ± 0,90 |
| Conta própria com CNPJ | Superior completo | 4.712 | 2.649,6 | 2.649.571 | 0,00% | 5.000* | 40* | 28,85 ± 1,03 |
| Conta própria sem CNPJ | Total | 47.641 | 18.965,7 | 18.965.705 | 0,00% | 1.518 ± 6 | 40* | 10,68 ± 0,47 |
| Conta própria sem CNPJ | Médio completo | 14.867 | 6.686,2 | 6.686.226 | 0,00% | 1.600 ± 67 | 40* | 11,54 ± 0,23 |
| Conta própria sem CNPJ | Superior completo | 4.892 | 2.457,7 | 2.457.653 | 0,00% | 3.000* | 40* | 21,63 ± 2,05 |

"Total" junta todas as escolaridades do grupo, inclusive as que na tabela do Databricks aparecem como Outros. "Soma do peso inteiro" é o que a coluna `peso` da tabela soma. As 45 medianas são as mesmas com o peso original e com o inteiro.

## Diferença entre os grupos

| Diferença | Escolaridade | Renda | Valor (R$) | Margem (R$) | Cabe na margem |
| --- | --- | --- | ---: | ---: | ---: |
| Servidor estatutário menos Conta própria com CNPJ | Médio completo | por mês | -300 | 190 | não |
| Servidor estatutário menos Conta própria com CNPJ | Médio completo | por hora | -1,15 | 1,53 | sim |
| Servidor estatutário menos Conta própria com CNPJ | Superior completo | por mês | 230 | 364 | sim |
| Servidor estatutário menos Conta própria com CNPJ | Superior completo | por hora | 5,77 | 1,03 | não |
| Sem carteira privado menos CLT privado | Superior completo | por mês | 0 | 234 | sim |
| Sem carteira privado menos CLT privado | Superior completo | por hora | 3,15 | 1,64 | não |

A diferença é recalculada com cada um dos 200 pesos de replicação, e a margem, de 95%, sai dela, não da soma das margens de cada grupo. Quando a diferença cabe na margem, os dados não mostram quem ganha mais; isso não prova que os dois ganham igual.

## Como ler

- **0% sem renda não quer dizer que todos responderam.** O IBGE imputa o rendimento de quem não respondeu, e o arquivo não marca quais valores são imputados. A não resposta não pode ser medida aqui.
- **Os sem renda** recebem só benefícios ou não recebem nada. Na tabela a renda deles é vazia, não zero.
- **Margem zero não é valor exato.** Em 23 das 45 medianas, os 200 pesos de replicação deram o mesmo número, quase sempre redondo. A margem não cobre erro nem arredondamento de quem responde.
- **Horas andam em degraus.** Uma margem em horas vem de a mediana trocar de um valor redondo para outro, não de um intervalo contínuo.
- **Renda por hora** é a renda do mês dividida por (horas por semana × 52 / 12), a mesma conta usada com a RAIS.

## Margem de erro e critério

A mediana é recalculada com cada um dos 200 pesos de replicação. O erro padrão é a raiz da soma dos quadrados das distâncias até a estimativa, dividida por 199, e a margem é 1,96 vez isso. A fórmula não aparece nas notas técnicas consultadas; ela foi validada por reproduzir os CVs que o IBGE publica: os da tabela acima e, conferidos à parte, os da renda média de quatro posições (tabela 5439).

| Situação | Critério |
|---|---|
| Confiável | CV até 15% e pelo menos 100 entrevistados |
| Não confiável | CV acima de 30% ou menos de 50 entrevistados |
| Cautela | o que fica no meio |

Os cortes são escolha deste estudo, fixados antes de ver os resultados; não são regra do IBGE. Nenhuma das 45 medianas foi reprovada. O maior CV foi 4,8%.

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
