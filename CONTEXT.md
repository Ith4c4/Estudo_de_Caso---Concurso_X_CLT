# Glossário do projeto

- **Vínculo:** uma relação de emprego na RAIS. Uma pessoa pode ter mais de um.
- **Servidor:** vínculo estatutário efetivo no setor público. Aproximação para "concursado". Comissionados, temporários, cedidos, militares e militares não confirmados ficam fora deste grupo, à parte.
- **Militar:** vínculo em órgão público com ocupação do grupo 0 da CBO (Forças Armadas, policiais e bombeiros militares) **e** categoria do trabalhador 307 ou 314. Grupo próprio.
- **Militar não confirmado** (`militar_nao_confirmado`): em órgão público, só uma das duas fontes aponta militar: ocupação do grupo 0 da CBO sem categoria 307/314, ou categoria 307/314 sem essa ocupação. É contado e fica fora das comparações. Hipótese, não confirmada: parte dos que têm só a ocupação seria um segundo vínculo.
- **Servidor cedido** (`servidor_cedido`): seria servidor, mas a categoria do trabalhador é 410 (cedido ou em exercício em outro órgão, informado pelo destino). É contado e fica fora das comparações. Possível contagem dupla com o órgão de origem: é hipótese, não confirmada.
- **Celetista privado:** vínculo CLT em organização não pública e não estatal. É o grupo de comparação.
- **Celetista público:** CLT em órgão da administração pública (natureza jurídica começa com 1), empresa pública (2011) ou sociedade de economia mista (2038). Fica em grupo separado.
- **Esfera:** municipal, estadual ou federal, pela natureza jurídica. Sem esfera única: "não classificado", e é contado. Os códigos estão no plano da fase A.
- **Escolaridade:** grau de instrução informado na RAIS. Comparações sempre dentro do mesmo grau.
- **Salário:** remuneração mensal média do ano de cada vínculo. Entre vínculos, usar a mediana. A visão principal é mensal; há uma segunda visão por hora contratada.
- **Tempo de emprego:** há quanto tempo a pessoa está no emprego em 31/12 (não é a duração total do vínculo). Aproximação para "estabilidade".
- **Tempo de casa** (`tempo_casa`, na gold): `todos` ou `ate_36_meses` (até 36 meses no emprego atual em 31/12). O segundo está contido no primeiro: **nunca somar os dois**.
- **Depende da comparação:** recorte em que não se afirma ganha, empata nem perde: a conta direta e a ajustada discordam, o ajuste cobre menos de 90%, há menos de 100 salários, ou o resultado federal muda sem o DF.
- **Vínculos analisados:** os ativos em 31/12 e não abandonados.
- **Vínculo abandonado:** pela nota técnica da RAIS 2025 (seção 16), o que atende a todos estes critérios: sem desligamento formal no eSocial; sem remuneração informada no ano-base inteiro; e CNPJ do estabelecimento em situação "diferente de ativa" na Receita Federal. Fica fora do estoque oficial.
- **Bronze / silver / gold:** dado bruto / limpo e padronizado / agregado para análise.

## Fase B (Brasil)
- **Servidor novo:** vínculo de servidor ativo em 31/12/2025 com até 36 meses no emprego ("até 3 anos de casa"). O privado da comparação tem o mesmo recorte.
- **Conta direta:** mediana do servidor contra a do privado, como está.
- **Conta ajustada** ("cidades parecidas"): o privado é recalculado com a mesma distribuição de estado e tamanho de cidade dos servidores. A conta com **idade** acrescenta a faixa de idade; é teste de robustez e não muda o resultado.
- **Ganha, empata, perde:** empate é de -5% a +5%. Só vale quando a conta direta e a ajustada concordam.
- **Falta salário:** mais de 20% dos vínculos sem remuneração; não há resultado.
- **Mandado embora:** desligamento com ou sem justa causa, entre quem começou o ano empregado. Pedido, acordo, fim de contrato e empresa encerrada não contam.
- **Parte da prefeitura:** quanto do emprego formal da faixa de cidade é do município (efetivos, comissionados, temporários e CLT). Sem o DF.

## Organização no Databricks
- Um catálogo por projeto, com os schemas `bronze`, `silver` e `gold`. O deste é `rais_concurso`.
- Pipelines, dashboards e outros recursos começam com o nome do projeto (`rais_concurso`). Exceção: o nome de exibição do painel é `concurso-ou-clt`, o nome público do projeto.
- Nada deste projeto vai no catálogo `workspace`.

## Fonte dos códigos
Os códigos e nomes de coluna que definem cada grupo devem ser confirmados no dicionário oficial da RAIS antes de implementar.
