# Salário faltando: RAIS 2025, RJ

Gerado no PC por `src/ingestao/sem_salario.py`, sobre os vínculos analisados de servidores efetivos e celetistas privados. Só contagens, percentuais e medianas. "Sem salário" é remuneração média do ano zerada ou vazia.

## Resumo
- Faltam 10,1% entre os efetivos e 8,1% entre os celetistas privados. Nenhuma das três esferas passa do limite de 20%.
- A falta não é ao acaso: é maior entre os mais velhos.
- Ajustando pelo perfil de quem falta, as medianas gerais de salário mudam pouco (servidor +1,3%, privado +0,4%).
- Os servidores cedidos têm todos menos de 10 horas de contrato, e por isso um salário por hora irreal.

## Por esfera
| Grupo | Esfera | Vínculos | Sem salário |
|---|---|---|---|
| Celetista privado | não se aplica | 3.547.678 | 8,1% |
| Servidor | municipal | 317.772 | 9,4% |
| Servidor | estadual | 139.588 | 9,8% |
| Servidor | federal | 93.466 | 13,0% |
| Servidor | não classificado | 50 | 40,0% |

Os 50 "não classificados" não pertencem a uma esfera única; são 0,01% dos efetivos.

## Onde a falta se concentra
A base não identifica o órgão. A combinação de natureza jurídica e município é o mais perto que ela chega.

| Natureza, no município do Rio | Efetivos | Sem salário | Parte de todos os efetivos sem salário |
|---|---|---|---|
| 1023 (Executivo estadual) | 98.620 | 9,4% | 16,6% |
| 1244 (município) | 74.859 | 9,1% | 12,2% |
| 1015 (federal) | 32.694 | 20,4% | 12,0% |
| 1066 (Legislativo municipal) | 3.092 | 81,3% | 4,5% |
| 1171 (órgão autônomo estadual) | 4.807 | 38,9% | 3,4% |

No RJ inteiro, outras naturezas acima de 20%: 1066 (52,3%), 1171 (38,9%), 1031 (Executivo municipal, 33,6%), 1120 (autarquia municipal, 25,2%) e 1015 (20,4%). Há órgãos que quase não informaram, mas eles não explicam a maior parte da falta.

No setor privado não há concentração: a natureza 2062 tem 8,6% sem salário e responde por 70% dos faltantes, perto do seu peso no grupo.

Nomes conferidos na estrutura detalhada da CONCLA 2021 (o dicionário da RAIS não os traz): 1066 é Órgão Público do Poder Legislativo Municipal e 1171 é Órgão Público Autônomo Estadual ou do Distrito Federal.

## Quem são os sem salário
| Grupo | Salário | Vínculos | Idade mediana | Tempo mediano (meses) | Superior completo ou mais | Médio completo |
|---|---|---|---|---|---|---|
| Privado | com | 3.259.240 | 38 | 21,9 | 21,8% | 56,4% |
| Privado | sem | 288.438 | 45 | 71,0 | 13,6% | 53,7% |
| Servidor | com | 495.060 | 50 | 185,3 | 68,7% | 23,0% |
| Servidor | sem | 55.816 | 57 | 201,9 | 67,4% | 21,4% |

| Idade | Privado sem salário | Servidor sem salário |
|---|---|---|
| até 29 | 4,6% | 6,6% |
| 30 a 39 | 6,6% | 8,3% |
| 40 a 49 | 7,5% | 6,9% |
| 50 a 59 | 10,4% | 7,3% |
| 60 ou mais | 23,5% | 19,5% |

Por escolaridade, a falta é maior nos graus mais baixos: entre 12% e 18% até o fundamental completo (10,7% entre servidores analfabetos), contra 5% a 10% no superior completo.

Uma explicação possível é que parte sejam vínculos afastados o ano inteiro. É hipótese: não coletamos dados de afastamento.

## A mediana muda?
Cada vínculo com salário passa a representar também os sem salário da mesma esfera, natureza jurídica, escolaridade, faixa de idade e faixa de tempo de emprego.

| Grupo | Esfera | Mediana observada (R$) | Reponderada (R$) |
|---|---|---|---|
| Privado | todas | 2.282,94 | 2.292,36 |
| Servidor | todas | 5.925,57 | 6.000,00 |
| Servidor | municipal | 4.676,69 | 4.700,80 |
| Servidor | estadual | 6.302,50 | 6.317,42 |
| Servidor | federal | 13.718,86 | 13.329,57 |

Ficaram sem ninguém parecido 489 vínculos privados e 517 de servidores.

**Limite deste teste:** ele supõe que, entre pessoas parecidas, a falta não depende do salário. Se dentro de cada célula faltarem justamente os maiores salários, ele não detecta.

O tempo de emprego usa todos os vínculos. Só com os que têm salário, a mediana do privado cairia de 23,9 para 21,9 meses, e a do servidor de 186,5 para 185,3.

## Categoria do trabalhador
Categorias com 500 vínculos ou mais, e os cedidos (descrições da Tabela 01 do eSocial).

| Grupo | Categoria | Vínculos | Sem salário | Horas medianas | Salário mediano (R$) | Por hora (R$) |
|---|---|---|---|---|---|---|
| Privado | 101 Empregado geral | 3.487.310 | 7,3% | 44 | 2.287,73 | 12,60 |
| Privado | 111 Intermitente | 60.273 | 57,9% | 48 | 1.585,63 | 5,41 |
| Servidor | 301 Cargo efetivo | 536.520 | 9,1% | 40 | 5.965,05 | 36,29 |
| Servidor | 309 Agente público, outros | 8.608 | 48,1% | 40 | 3.918,44 | 24,03 |
| Servidor | 410 Cedido | 5.748 | 49,2% | 2 | 4.000,00 | 464,48 |

A categoria 410 é informada pelo órgão de destino. A mesma pessoa pode aparecer também no órgão de origem, o que é hipótese: não há identificador de pessoa.

## Horas contratadas
| Horas por semana | Privado | Por hora (R$) | Servidor | Por hora (R$) |
|---|---|---|---|---|
| zero ou vazio | 3.384 | - | 1 | - |
| menos de 10 | 43.337 | 83,64 | 5.773 | 464,65 |
| 10 a 19 | 34.649 | 33,56 | 1.737 | 69,67 |
| 20 a 29 | 87.421 | 23,03 | 25.056 | 56,02 |
| 30 a 39 | 338.638 | 16,26 | 18.803 | 33,31 |
| 40 a 44 | 2.699.699 | 12,06 | 499.465 | 35,10 |
| mais de 44 | 340.550 | 9,73 | 41 | 15,00 |

Dos 5.774 servidores com horas entre 1 e 9 ou zeradas, 5.748 são os cedidos.

| Mediana por hora (R$) | Com todos | Sem menos de 10 horas |
|---|---|---|
| Privado | 12,57 | 12,48 |
| Servidor | 36,43 | 36,18 |

A mediana geral aguenta. Recortes pequenos com muitos cedidos podem não aguentar.

## Sensibilidade
| Recorte | Vínculos | Salário mediano (R$) | Por hora (R$) | Tempo mediano (meses) |
|---|---|---|---|---|
| Servidor, todos | 550.876 | 5.925,57 | 36,43 | 186,5 |
| Servidor, sem cedidos | 545.128 | 5.938,18 | 36,18 | 187,1 |
| Privado, todos | 3.547.678 | 2.282,94 | 12,57 | 23,9 |
| Privado, sem intermitentes | 3.487.405 | 2.287,71 | 12,60 | 24,0 |

## Decisão (2026-12-24)
Os efetivos cedidos formam o grupo `servidor_cedido`, contado e fora das comparações. Possível contagem dupla com o órgão de origem é hipótese. Os intermitentes seguem no privado. As seções acima foram medidas com os cedidos dentro de servidor.

Cedidos (410) por grupo: 5.748 em `servidor_cedido`, 2.041 em `militar_nao_confirmado`, 158 em `outros`; nenhum em `celetista_publico` ou `celetista_privado`.

### Servidor sem os cedidos
| Esfera | Vínculos | Sem salário | Salário mediano (R$) | Por hora (R$) | Tempo mediano (meses) |
|---|---|---|---|---|---|
| municipal | 316.003 | 9,2% | 4.675,74 | 28,84 | 168,3 |
| estadual | 137.270 | 9,2% | 6.317,42 | 36,45 | 222,8 |
| federal | 91.855 | 12,3% | 13.844,82 | 79,87 | 195,2 |
| todas | 545.128 | 9,7% | 5.938,18 | 36,18 | 187,1 |
