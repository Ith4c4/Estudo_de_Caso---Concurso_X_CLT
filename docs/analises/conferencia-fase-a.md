# Conferência da fase A: RAIS 2025, RJ

Gerada no PC por `src/ingestao/conferencia.py`. Só contagens, percentuais e medianas.

## Contagem oficial
| | Vínculos |
|---|---|
| Linhas do RJ | 6.897.057 |
| Inativos em 31/12 | 1.962.053 |
| Ativos abandonados | 63.722 |
| **Analisados** | **4.871.282** |
| Total oficial (Tabela 2) | 4.871.282 |

Diferença: zero.

## Militares: CBO grupo 0 x categorias 307 e 314
| Situação | Vínculos |
|---|---|
| Apontados pelas duas fontes | 219.925 |
| Só pela CBO | 24.579 |
| Só pela categoria | 0 |

Divergência de **10,05%**, acima do limite de 1% do plano. Há ainda 2 vínculos com CBO do grupo 0 fora de órgão público, que não contam como militares.

### Comparação
| Recorte | Vínculos | Sem salário | Idade mediana | Salário mediano (R$) | Tempo mediano (meses) |
|---|---|---|---|---|---|
| Militar, duas fontes | 219.925 | 44,5% | 36 | 8.822,87 | 119,6 |
| Militar, só CBO | 24.579 | 65,9% | 42 | 2.856,84 | 69,0 |
| Servidor | 550.876 | 10,1% | 50 | 5.925,57 | 186,5 |

### Só CBO, por esfera e natureza jurídica
| Esfera | Natureza | Vínculos |
|---|---|---|
| Estadual | 1023 | 24.451 |
| Municipal | 1066 | 88 |
| Estadual | 1112 | 14 |
| Municipal | 1244 | 10 |
| Estadual | 1147 | 8 |
| Federal | 1015 | 5 |
| Federal | 1074 | 3 |

Os casos municipais, suspeitos porque município não tem militar, são 98.

### Só CBO, por começo da CBO
| Começo | Vínculos | Sem salário | Idade mediana |
|---|---|---|---|
| PM (02) | 24.442 | 65,9% | 42 |
| Bombeiro (03) | 114 | 49,1% | 48 |
| Forças Armadas (01) | 23 | 82,6% | 54 |

Por categoria: 309 (22.524), 410 (2.041), 306 (7), 301 (5), 302 (2). Por tipo de vínculo: 30 (24.570), 96 (7), 35 (2).

### Só PM, por categoria
O "só CBO" é quase todo PM, e o grupo confirmado é em sua maioria das Forças Armadas. Esta é a comparação dentro da mesma corporação.

| Categoria | Vínculos | Sem salário | Idade mediana | Salário mediano (R$) | Tempo mediano (meses) | Horas medianas |
|---|---|---|---|---|---|---|
| 307 Militar dos Estados e DF | 47.542 | 6,4% | 44 | 10.449,65 | 189,0 | 40 |
| 309 Agente público, outros | 22.480 | 68,4% | 42 | 2.380,70 | 71,0 | 40 |
| 410 Cedido ou em exercício em outro órgão | 1.955 | 37,7% | 44 | 4.700,00 | 45,2 | 2 |

Descrições das categorias pela Tabela 01 do eSocial. A 410 é informada pelo órgão de destino, então a mesma pessoa pode aparecer também no órgão de origem. Os salários e tempos bem menores levantam a hipótese de um possível segundo vínculo, e não o emprego principal de um PM. É uma hipótese: a base pública não tem identificador de pessoa para confirmar.

Os nomes das ocupações de 6 dígitos da CBO não constam no dicionário da RAIS (não confirmados aqui).

## Efeito das opções
| Recorte | Vínculos | Sem salário | Salário mediano (R$) | Tempo mediano (meses) |
|---|---|---|---|---|
| Militar, opção B (regra anterior) | 244.504 | 46,6% | 8.539,21 | 101,8 |
| Militar, opção A (adotada) | 219.925 | 44,5% | 8.822,87 | 119,6 |
| Servidor, opções A e B | 550.876 | 10,1% | 5.925,57 | 186,5 |
| Servidor, opção C | 575.446 | 12,5% | 5.824,64 | 179,9 |

- **A:** militar é só quem as duas fontes apontam; os 24.579 ficam em grupo próprio, contados e fora das comparações.
- **B:** mantém a regra atual (CBO grupo 0) e registra a ressalva.
- **C:** militar é só quem tem categoria 307 ou 314; os demais seguem o tipo de vínculo e quase todos viram servidores.

**Decisão (2026-12-24): opção A.** Os 24.579 formam o grupo `militar_nao_confirmado`, contado e fora das comparações. "Possível segundo vínculo" é uma hipótese, não um fato.
