# Fase B: o que as medições dizem (Parada 2, 2026-12-25)

Números em [fase-b-medicoes.md](fase-b-medicoes.md). Aqui se avalia se os dados servem para cada pergunta, não a resposta.

## Condições da parada
| Condição | Medido | Disparou? |
|---|---|---|
| Mais de 20% sem salário entre servidores municipais em mais de 5 estados | 1 estado (AP, 37,0%) | não |
| Mais de 30% dos servidores municipais em 411005 | 2,6% no Brasil | não |
| Militares ou cedidos muito diferentes do RJ | ver abaixo | **sim** |

## As quatro perguntas
| Pergunta | Situação | O que sustenta |
|---|---|---|
| B1, municipal por estado | de pé, com ressalva | Saem da contagem por salário faltando: 3 estados no médio, todos (AP, MA, PE), e 1 nos outros três recortes. SP tem 27,5% de CLT na prefeitura, perto do corte de 30%. |
| B2, profissões | de pé, com ressalva | Sem salário no Brasil: 8,3% municipal, 11,5% estadual, 15,9% federal; no DF federal 31,5%, no TO estadual 23,2% e em RO estadual 22,7%. 411005 chega a 17,8% nos estaduais do PI. Militares contados como servidor estadual. |
| B3, quem é mandado embora | de pé, com ressalva | Não depende de salário. Militares contados como servidor estadual (em RR, 2.968 de 19.865, cerca de 15%). Tempo de casa não informado: 17.269 vínculos no Brasil (0,03%), 58 deles de abandonados, fora da conta principal. |
| B4, cidade pequena | de pé, com ressalva | Todos os municípios ligados ao IBGE. No AP falta salário em 37,0% dos servidores municipais. |

## Militares: a regra feita no RJ não vale igual no Brasil
- Em RR (2.968) e RN (2.797), e também no CE (2.246), PI, MS, AL, DF, SC e PB, há vínculos com categoria de militar (307) e sem CBO militar que ficam como **servidor estadual**. No RJ não há nenhum.
- Só pela CBO (fora das comparações): 23 estados fogem do RJ, 21 deles para baixo. O RJ (28,9%) é a exceção; acima dele, AM (92,0%) e PA (57,9%).
- Sem salário: 98,5% no PA e 100% nos federais do DF. Os militares **identificados** não entram nas comparações; os 10.868 só com a categoria (nas nove UFs com 100 ou mais) entram hoje como servidor estadual.

Correção de 2026-12-25: a primeira versão media o salário faltando e a 411005 com os cedidos dentro. Sem eles, o AP estadual deixou de fugir do padrão e as marcas da B1 não mudaram.

## Decidido
Regra aplicada na tarefa 8: **11.079 vínculos analisados** (11.281 em todas as linhas) saíram de "servidor" para `militar_nao_confirmado`. As 683 linhas da gold do Rio ficaram idênticas. As medições foram geradas de novo: a PI estadual em 411005 passou a 16,5%.

## O que foi proposto na parada
1. **Militar só pela categoria:** passar para `militar_nao_confirmado`, fora das comparações. O Rio não muda.
2. **AP, médio, até 36 meses:** 97 salários de servidor municipal, menos de 100, sem marca de salário faltando. Para os estados somarem 26, proposta: "depende da comparação", motivo "poucos salários".
