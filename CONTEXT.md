# Glossário do projeto

- **Vínculo:** uma relação de emprego na RAIS. Uma pessoa pode ter mais de um.
- **Servidor:** vínculo estatutário efetivo no setor público. Aproximação para "concursado". Comissionados (não efetivos) e militares ficam fora deste grupo, à parte.
- **Celetista privado:** vínculo CLT em organização não pública. É o grupo de comparação.
- **Celetista público:** CLT em órgão ou estatal. Fica em grupo separado, fora dos dois acima.
- **Esfera:** municipal, estadual ou federal.
- **Escolaridade:** grau de instrução informado na RAIS. Comparações sempre dentro do mesmo grau.
- **Salário:** remuneração mensal média do ano de cada vínculo. Entre vínculos, usar a mediana. A visão principal é mensal; há uma segunda visão por hora contratada.
- **Tempo de emprego:** há quanto tempo a pessoa está no emprego em 31/12 (não é a duração total do vínculo). Aproximação para "estabilidade".
- **Vínculos analisados:** os ativos em 31/12.
- **Bronze / silver / gold:** dado bruto / limpo e padronizado / agregado para análise.

## Organização no Databricks
- Um catálogo por projeto, com os schemas `bronze`, `silver` e `gold`. O deste é `rais_concurso`.
- Pipelines, dashboards e outros recursos começam com o nome do projeto (`rais_concurso`).
- Nada deste projeto vai no catálogo `workspace`.

## Fonte dos códigos
Os códigos e nomes de coluna que definem cada grupo devem ser confirmados no dicionário oficial da RAIS antes de implementar.
