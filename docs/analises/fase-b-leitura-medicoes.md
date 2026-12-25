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
| B2, profissões | de pé, com ressalva | 411005 é baixo no município, mas chega a 17,6% nos estaduais do PI. Militares contados como servidor estadual em RR e RN. GO estadual tem 14,3% de cedidos, fora da comparação. |
| B3, quem é mandado embora | de pé | Não depende de salário. Tempo de casa não informado: 17.269 vínculos no Brasil (0,03%). |
| B4, cidade pequena | de pé, com ressalva | Todos os municípios ligados ao IBGE. No AP falta salário em 37,0% dos servidores municipais. |

## Militares: a regra feita no RJ não vale igual no Brasil
- Em RR (2.968) e RN (2.797), e também no CE (2.246), PI, MS, AL, DF, SC e PB, há vínculos com categoria de militar (307) e sem CBO militar que ficam como **servidor estadual**. No RJ não há nenhum.
- Só pela CBO (fora das comparações): 92,0% no AM e 57,9% no PA, contra 28,9% no RJ.
- Sem salário: 98,5% no PA e 100% nos federais do DF. Militares não entram em nenhuma das quatro comparações.

## Para decidir
1. **Militar só pela categoria:** passar para `militar_nao_confirmado`, fora das comparações. O Rio não muda.
2. **AP, médio, até 36 meses:** 97 salários de servidor municipal, menos de 100, sem marca de salário faltando. Para os estados somarem 26, proposta: "depende da comparação", motivo "poucos salários".
