SELECT grupo,
  SUM(peso) AS pessoas,
  percentile(renda_mes, 0.5, peso) AS mes,
  round(percentile(renda_hora, 0.5, peso), 2) AS hora
FROM rais_concurso.bonus_pnad.trabalhadores
WHERE escolaridade = 'Superior completo'
  AND grupo IN ('CLT privado', 'Sem carteira privado')
GROUP BY grupo
