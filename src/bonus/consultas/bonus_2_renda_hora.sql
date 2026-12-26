SELECT grupo, percentile(renda_hora, 0.5, peso) AS renda
FROM rais_concurso.bonus_pnad.trabalhadores
WHERE escolaridade = 'Superior completo'
GROUP BY grupo
ORDER BY renda DESC
