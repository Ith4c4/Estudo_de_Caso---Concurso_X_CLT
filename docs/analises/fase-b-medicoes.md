# Fase B: medições antes de calcular

Vínculos ativos em 31/12 e não abandonados, RAIS 2025. Gerado por `medir_brasil.py`.

Já com a regra de 2026-12-25: só uma fonte apontando militar é `militar_nao_confirmado`.

**⚠ foge do RJ:** distância do RJ, na mesma esfera, maior que o limite escrito em cada tabela, só em recortes com pelo menos 1.000 vínculos. Os limites foram fixados antes de ver os números.

## 1. Servidor sem salário (⚠ a mais de 10 pontos do RJ)

| UF | municipal % | municipal base | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|---:|---:|
| RO | 6,1 | 43.241 | 22,7 ⚠ | 31.221 | 9,1 | 10.147 |
| AC | 7,0 | 17.212 | 11,0 | 21.573 | 6,5 | 3.447 |
| AM | 10,6 | 74.369 | 7,3 | 57.496 | 7,3 | 9.422 |
| RR | 10,4 | 20.568 | 5,4 | 16.539 | 6,4 | 5.298 |
| PA | 10,6 | 176.873 | 8,3 | 63.422 | 12,9 | 20.824 |
| AP | 36,9 ⚠ | 12.507 | 17,0 | 19.297 | 4,5 | 8.218 |
| TO | 9,9 | 45.359 | 23,2 ⚠ | 35.758 | 5,0 | 4.736 |
| MA | 19,6 ⚠ | 176.036 | 8,0 | 54.133 | 11,3 | 11.330 |
| PI | 13,6 | 91.304 | 11,4 | 38.927 | 6,6 | 8.669 |
| CE | 15,4 | 225.226 | 9,8 | 71.594 | 13,1 | 19.321 |
| RN | 10,3 | 75.057 | 10,4 | 45.381 | 6,4 | 13.141 |
| PB | 6,6 | 105.238 | 10,2 | 32.346 | 8,5 | 16.140 |
| PE | 15,9 | 164.057 | 9,0 | 88.169 | 10,8 | 30.613 |
| AL | 12,9 | 89.532 | 9,0 | 32.627 | 7,1 | 7.971 |
| SE | 10,8 | 44.435 | 11,1 | 21.055 | 8,9 | 6.824 |
| BA | 8,7 | 314.706 | 15,3 | 78.030 | 10,7 | 24.807 |
| MG | 5,7 | 456.807 | 14,9 | 177.142 | 9,6 | 57.897 |
| ES | 5,4 | 74.211 | 4,8 | 24.507 | 6,8 | 10.272 |
| RJ | 9,2 | 316.003 | 9,2 | 137.270 | 12,3 | 91.855 |
| SP | 4,1 | 730.367 | 15,1 | 361.465 | 14,3 | 56.047 |
| PR | 3,2 | 294.652 | 1,1 | 107.245 | 16,6 | 28.245 |
| SC | 3,1 | 157.497 | 1,9 | 52.309 | 9,6 | 22.397 |
| RS | 3,7 | 244.250 | 9,7 | 75.841 | 12,1 | 38.738 |
| MS | 4,5 | 77.630 | 2,1 | 32.562 | 13,4 | 10.735 |
| MT | 17,0 | 94.331 | 7,5 | 43.705 | 5,3 | 9.055 |
| GO | 9,3 | 165.325 | 15,2 | 58.580 | 7,4 | 14.306 |
| DF | - | 0 | 18,1 | 105.989 | 31,5 ⚠ | 171.637 |

Fora do padrão: RO estadual 22,7%, AP municipal 36,9%, TO estadual 23,2%, MA municipal 19,6%, DF federal 31,5%. RJ: municipal 9,2%, estadual 9,2%, federal 12,3%.

**Brasil, servidor sem salário:** municipal 8,3%, estadual 11,5%, federal 15,9%. Cedidos ficam fora, como nas comparações.

## 1b. CLT privado sem salário (⚠ a mais de 10 pontos do RJ)

| UF | nao_se_aplica % | nao_se_aplica base |
|---|---:|---:|
| RO | 8,6 | 266.086 |
| AC | 6,9 | 94.197 |
| AM | 7,0 | 520.499 |
| RR | 6,7 | 70.153 |
| PA | 5,9 | 906.848 |
| AP | 14,4 | 93.951 |
| TO | 6,4 | 199.977 |
| MA | 6,7 | 573.113 |
| PI | 6,3 | 335.583 |
| CE | 5,3 | 1.288.314 |
| RN | 6,0 | 490.520 |
| PB | 5,9 | 487.237 |
| PE | 6,2 | 1.398.485 |
| AL | 7,7 | 397.316 |
| SE | 7,3 | 309.546 |
| BA | 6,4 | 1.955.259 |
| MG | 6,7 | 4.433.390 |
| ES | 6,7 | 844.485 |
| RJ | 8,1 | 3.547.678 |
| SP | 6,0 | 13.359.735 |
| PR | 6,1 | 3.014.290 |
| SC | 6,0 | 2.443.406 |
| RS | 6,9 | 2.585.566 |
| MS | 7,8 | 592.317 |
| MT | 7,0 | 827.596 |
| GO | 7,2 | 1.378.381 |
| DF | 10,1 | 879.229 |

Fora do padrão: nenhum. RJ: nao_se_aplica 8,1%.

## 1c. Recorte da B1: servidor municipal x CLT privado

Estados (sem o DF) com mais de 20% sem salário em um dos lados, ou menos de 100 salários.

| Escolaridade | Tempo de casa | Mais de 20% sem salário | Menos de 100 salários |
|---|---|---|---|
| Médio completo | todos | AP, MA, PE | nenhum |
| Médio completo | até 36 meses | MA | AP |
| Superior completo | todos | AP | nenhum |
| Superior completo | até 36 meses | AP | AP |

## 2a. Militar (duas fontes) sem salário (⚠ a mais de 20 pontos do RJ)

| UF | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|
| RO | 2,9 | 4.518 | 0,0 | 2 |
| AC | 7,7 | 2.871 | - | 0 |
| AM | 0,7 | 918 | - | 0 |
| RR | - | 0 | 62,5 | 32 |
| PA | 98,5 ⚠ | 5.114 | - | 0 |
| AP | 9,3 | 4.869 | 0,0 | 1 |
| TO | 21,9 | 4.591 | - | 0 |
| MA | - | 0 | - | 0 |
| PI | 7,1 | 7.178 | - | 0 |
| CE | 11,3 | 25.123 | - | 0 |
| RN | 5,9 | 8.341 | - | 0 |
| PB | 7,2 | 13.236 | - | 0 |
| PE | 6,8 | 21.764 | - | 0 |
| AL | 4,8 | 8.697 | - | 0 |
| SE | 6,5 | 7.373 | - | 0 |
| BA | 8,1 | 33.539 | - | 0 |
| MG | 1,7 ⚠ | 47.516 | - | 0 |
| ES | 1,5 ⚠ | 10.795 | - | 0 |
| RJ | 22,2 | 60.110 | 52,9 | 159.815 |
| SP | 20,4 | 90.354 | - | 0 |
| PR | 0,0 ⚠ | 18.428 | - | 0 |
| SC | 0,2 ⚠ | 12.252 | - | 0 |
| RS | 2,9 | 20.550 | 100,0 | 1 |
| MS | 0,3 ⚠ | 6.122 | - | 0 |
| MT | 19,9 | 9.681 | - | 0 |
| GO | 9,8 | 16.265 | - | 0 |
| DF | 42,6 ⚠ | 31.182 | 100,0 ⚠ | 333.406 |

Fora do padrão: PA estadual 98,5%, MG estadual 1,7%, ES estadual 1,5%, PR estadual 0,0%, SC estadual 0,2%, MS estadual 0,3%, DF estadual 42,6%, DF federal 100,0%. RJ: estadual 22,2%, federal 52,9%.

## 2b. Militar só pela CBO, sobre os que têm CBO militar (⚠ a mais de 10 pontos do RJ)

| UF | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|
| RO | 2,0 ⚠ | 4.611 | 0,0 | 2 |
| AC | 12,2 ⚠ | 3.269 | - | 0 |
| AM | 92,0 ⚠ | 11.444 | 100,0 | 1 |
| RR | 100,0 | 47 | 0,0 | 32 |
| PA | 57,9 ⚠ | 12.148 | - | 0 |
| AP | 2,4 ⚠ | 4.990 | 0,0 | 1 |
| TO | 5,7 ⚠ | 4.867 | - | 0 |
| MA | 100,0 | 167 | 100,0 | 2 |
| PI | 13,8 ⚠ | 8.324 | 100,0 | 4 |
| CE | 1,0 ⚠ | 25.378 | - | 0 |
| RN | 2,0 ⚠ | 8.507 | - | 0 |
| PB | 0,0 ⚠ | 13.236 | 100,0 | 1 |
| PE | 12,9 ⚠ | 25.000 | 100,0 | 2 |
| AL | 0,0 ⚠ | 8.698 | - | 0 |
| SE | 4,1 ⚠ | 7.685 | - | 0 |
| BA | 3,7 ⚠ | 34.816 | - | 0 |
| MG | 0,0 ⚠ | 47.526 | - | 0 |
| ES | 13,3 ⚠ | 12.445 | - | 0 |
| RJ | 28,9 | 84.583 | 0,0 | 159.823 |
| SP | 0,3 ⚠ | 90.596 | 100,0 | 4 |
| PR | 0,0 ⚠ | 18.428 | 100,0 | 3 |
| SC | 20,2 | 15.360 | - | 0 |
| RS | 1,5 ⚠ | 20.859 | 0,0 | 1 |
| MS | 11,9 ⚠ | 6.945 | - | 0 |
| MT | 9,7 ⚠ | 10.720 | - | 0 |
| GO | 1,0 ⚠ | 16.428 | - | 0 |
| DF | 0,0 ⚠ | 31.188 | 0,1 | 333.786 |

Fora do padrão: RO estadual 2,0%, AC estadual 12,2%, AM estadual 92,0%, PA estadual 57,9%, AP estadual 2,4%, TO estadual 5,7%, PI estadual 13,8%, CE estadual 1,0%, RN estadual 2,0%, PB estadual 0,0%, PE estadual 12,9%, AL estadual 0,0%, SE estadual 4,1%, BA estadual 3,7%, MG estadual 0,0%, ES estadual 13,3%, SP estadual 0,3%, PR estadual 0,0%, RS estadual 1,5%, MS estadual 11,9%, MT estadual 9,7%, GO estadual 1,0%, DF estadual 0,0%. RJ: estadual 28,9%, federal 0,0%.

## 2c. Militar só pela categoria, sem CBO militar (⚠ a mais de 10 pontos do RJ)

| UF | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|
| RO | 0,0 | 4.612 | 0,0 | 2 |
| AC | 0,2 | 3.276 | - | 0 |
| AM | 0,0 | 11.447 | 0,0 | 1 |
| RR | 98,4 ⚠ | 3.015 | 0,0 | 32 |
| PA | 0,1 | 12.160 | - | 0 |
| AP | 0,0 | 4.992 | 0,0 | 1 |
| TO | 0,0 | 4.867 | - | 0 |
| MA | 0,6 | 168 | 0,0 | 2 |
| PI | 7,9 | 9.034 | 0,0 | 4 |
| CE | 8,1 | 27.624 | - | 0 |
| RN | 24,7 ⚠ | 11.304 | - | 0 |
| PB | 1,6 | 13.454 | 0,0 | 1 |
| PE | 0,0 | 25.002 | 0,0 | 2 |
| AL | 6,4 | 9.294 | - | 0 |
| SE | 0,0 | 7.688 | - | 0 |
| BA | 0,0 | 34.816 | - | 0 |
| MG | 0,0 | 47.526 | - | 0 |
| ES | 0,0 | 12.445 | - | 0 |
| RJ | 0,0 | 84.583 | 0,0 | 159.823 |
| SP | 0,0 | 90.596 | 0,0 | 4 |
| PR | 0,5 | 18.517 | 0,0 | 3 |
| SC | 1,9 | 15.655 | - | 0 |
| RS | 0,1 | 20.883 | 50,0 | 2 |
| MS | 8,8 | 7.616 | - | 0 |
| MT | 0,0 | 10.720 | - | 0 |
| GO | 0,1 | 16.441 | - | 0 |
| DF | 1,2 | 31.555 | 0,0 | 333.786 |

Fora do padrão: RR estadual 98,4%, RN estadual 24,7%. RJ: estadual 0,0%, federal 0,0%.

## 2d. Cedidos, sobre servidores mais cedidos (⚠ a mais de 2 pontos do RJ)

| UF | municipal % | municipal base | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|---:|---:|
| RO | 2,3 | 44.247 | 0,8 | 31.480 | 3,2 | 10.482 |
| AC | 0,1 | 17.226 | 5,9 ⚠ | 22.920 | 3,7 | 3.578 |
| AM | 0,3 | 74.612 | 1,8 | 58.525 | 3,2 | 9.736 |
| RR | 0,0 | 20.577 | 2,1 | 16.897 | 4,2 ⚠ | 5.531 |
| PA | 0,0 | 176.945 | 2,1 | 64.799 | 2,1 | 21.279 |
| AP | 0,0 | 12.510 | 6,2 ⚠ | 20.579 | 1,4 | 8.337 |
| TO | 0,4 | 45.543 | 1,6 | 36.326 | 3,0 | 4.880 |
| MA | 0,0 | 176.042 | 0,8 | 54.594 | 4,9 ⚠ | 11.909 |
| PI | 0,3 | 91.581 | 3,4 | 40.317 | 3,5 | 8.979 |
| CE | 0,3 | 225.840 | 2,9 | 73.738 | 4,1 ⚠ | 20.148 |
| RN | 0,3 | 75.273 | 1,8 | 46.216 | 3,4 | 13.603 |
| PB | 0,3 | 105.569 | 3,4 | 33.489 | 3,7 ⚠ | 16.768 |
| PE | 1,3 | 166.217 | 3,3 | 91.137 | 3,7 | 31.795 |
| AL | 0,0 | 89.565 | 0,5 | 32.805 | 5,1 ⚠ | 8.402 |
| SE | 0,6 | 44.681 | 4,9 ⚠ | 22.132 | 3,5 | 7.068 |
| BA | 0,2 | 315.386 | 1,2 | 78.967 | 3,8 ⚠ | 25.780 |
| MG | 0,3 | 457.977 | 1,2 | 179.373 | 2,5 | 59.353 |
| ES | 1,1 | 75.007 | 2,4 | 25.109 | 2,8 | 10.568 |
| RJ | 0,6 | 317.772 | 1,7 | 139.588 | 1,7 | 93.466 |
| SP | 0,5 | 733.747 | 0,5 | 363.332 | 4,4 ⚠ | 58.597 |
| PR | 0,4 | 295.971 | 0,2 | 107.420 | 2,0 | 28.826 |
| SC | 0,3 | 157.995 | 1,2 | 52.948 | 1,4 | 22.719 |
| RS | 0,5 | 245.491 | 0,4 | 76.139 | 2,7 | 39.826 |
| MS | 0,7 | 78.143 | 1,2 | 32.971 | 2,6 | 11.023 |
| MT | 0,1 | 94.418 | 2,2 | 44.676 | 3,5 | 9.385 |
| GO | 1,5 | 167.789 | 14,3 ⚠ | 68.369 | 3,8 ⚠ | 14.866 |
| DF | - | 0 | 0,7 | 106.707 | 12,3 ⚠ | 195.615 |

Fora do padrão: AC estadual 5,9%, RR federal 4,2%, AP estadual 6,2%, MA federal 4,9%, CE federal 4,1%, PB federal 3,7%, AL federal 5,1%, SE estadual 4,9%, BA federal 3,8%, SP federal 4,4%, GO estadual 14,3%, GO federal 3,8%, DF federal 12,3%. RJ: municipal 0,6%, estadual 1,7%, federal 1,7%.

## 3. CLT de prefeitura, sobre CLT mais efetivos (acima de 30% o estado é marcado na B1) (⚠ a mais de 10 pontos do RJ)

| UF | municipal % | municipal base |
|---|---:|---:|
| RO | 6,5 | 46.267 |
| AC | 12,2 | 19.595 |
| AM | 8,9 | 81.671 |
| RR | 9,4 | 22.696 |
| PA | 1,9 | 180.243 |
| AP | 13,6 | 14.470 |
| TO | 0,6 | 45.623 |
| MA | 5,8 | 186.876 |
| PI | 3,6 | 94.687 |
| CE | 3,7 | 233.995 |
| RN | 1,3 | 76.033 |
| PB | 1,0 | 106.350 |
| PE | 7,3 | 176.895 |
| AL | 0,7 | 90.160 |
| SE | 5,2 | 46.863 |
| BA | 4,3 | 328.704 |
| MG | 6,9 | 490.626 |
| ES | 9,6 | 82.117 |
| RJ | 4,3 | 330.296 |
| SP | 27,5 ⚠ | 1.007.527 |
| PR | 11,0 | 330.969 |
| SC | 13,3 | 181.640 |
| RS | 7,9 | 265.140 |
| MS | 2,7 | 79.770 |
| MT | 1,8 | 96.018 |
| GO | 0,9 | 166.791 |
| DF | - | 0 |

Fora do padrão: SP municipal 27,5%. RJ: municipal 4,3%.

## 4. Servidores na ocupação genérica 411005 (⚠ a mais de 5 pontos do RJ)

| UF | municipal % | municipal base | estadual % | estadual base | federal % | federal base |
|---|---:|---:|---:|---:|---:|---:|
| RO | 0,6 | 43.241 | 7,2 ⚠ | 31.221 | 0,8 | 10.147 |
| AC | 0,7 | 17.212 | 2,8 | 21.573 | 1,4 | 3.447 |
| AM | 2,4 | 74.369 | 0,5 | 57.496 | 0,7 | 9.422 |
| RR | 0,9 | 20.568 | 0,9 | 16.539 | 1,3 | 5.298 |
| PA | 2,4 | 176.873 | 1,0 | 63.422 | 0,7 | 20.824 |
| AP | 2,2 | 12.507 | 2,8 | 19.297 | 0,4 | 8.218 |
| TO | 2,0 | 45.359 | 1,9 | 35.758 | 0,4 | 4.736 |
| MA | 1,8 | 176.036 | 12,2 ⚠ | 54.133 | 1,0 | 11.330 |
| PI | 6,6 | 91.304 | 16,5 ⚠ | 38.927 | 0,6 | 8.669 |
| CE | 4,0 | 225.226 | 1,8 | 71.594 | 1,1 | 19.321 |
| RN | 2,0 | 75.057 | 0,6 | 45.381 | 1,4 | 13.141 |
| PB | 1,2 | 105.238 | 1,7 | 32.346 | 1,7 | 16.140 |
| PE | 2,4 | 164.057 | 1,9 | 88.169 | 1,1 | 30.613 |
| AL | 1,2 | 89.532 | 0,4 | 32.627 | 1,0 | 7.971 |
| SE | 1,4 | 44.435 | 0,3 | 21.055 | 1,6 | 6.824 |
| BA | 2,8 | 314.706 | 4,8 | 78.030 | 0,8 | 24.807 |
| MG | 2,7 | 456.807 | 7,9 ⚠ | 177.142 | 1,5 | 57.897 |
| ES | 3,3 | 74.211 | 5,3 | 24.507 | 1,6 | 10.272 |
| RJ | 1,9 | 316.003 | 1,2 | 137.270 | 0,9 | 91.855 |
| SP | 3,8 | 730.367 | 4,3 | 361.465 | 0,3 | 56.047 |
| PR | 1,9 | 294.652 | 1,0 | 107.245 | 0,4 | 28.245 |
| SC | 2,7 | 157.497 | 0,3 | 52.309 | 0,8 | 22.397 |
| RS | 1,5 | 244.250 | 1,3 | 75.841 | 0,7 | 38.738 |
| MS | 0,6 | 77.630 | 1,1 | 32.562 | 1,2 | 10.735 |
| MT | 1,1 | 94.331 | 13,7 ⚠ | 43.705 | 1,1 | 9.055 |
| GO | 1,7 | 165.325 | 0,0 | 58.580 | 0,8 | 14.306 |
| DF | - | 0 | 3,0 | 105.989 | 0,2 | 171.637 |

Fora do padrão: RO estadual 7,2%, MA estadual 12,2%, PI estadual 16,5%, MG estadual 7,9%, MT estadual 13,7%. RJ: municipal 1,9%, estadual 1,2%, federal 0,9%.

**Brasil, servidores municipais em 411005: 2,6%** (limite da parada: 30%).

## 5. Tempo de casa incoerente (quem começou 2025 empregado)

| Lugar | Situação | Vínculos | De -1 a 0 (vira 0) | Abaixo de -1 (não informado) | Sem tempo | % não informado |
|---|---|---:|---:|---:|---:|---:|
| BR | ficou | 40.230.465 | 0 | 16.262 | 0 | 0,04 |
| BR | saiu | 16.801.962 | 326.804 | 949 | 0 | 0,01 |
| BR | abandonado | 719.923 | 0 | 58 | 0 | 0,01 |
| RJ | ficou | 3.446.385 | 0 | 3.102 | 0 | 0,09 |
| RJ | saiu | 1.219.187 | 22.697 | 147 | 0 | 0,01 |
| RJ | abandonado | 63.626 | 0 | 15 | 0 | 0,02 |
