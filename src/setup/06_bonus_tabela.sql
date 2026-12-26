-- Tabela do bônus, refeita a partir do Parquet no volume. Rodar depois do envio do arquivo.
-- Fonte: microdados e dicionário oficial da PNAD Contínua, 4º trimestre de 2025 (IBGE).

CREATE OR REPLACE TABLE rais_concurso.bonus_pnad.trabalhadores (
  grupo STRING COMMENT 'Tipo de trabalho principal: Servidor estatutário (sem militar), CLT privado, Sem carteira privado, Conta própria com CNPJ ou Conta própria sem CNPJ',
  escolaridade STRING COMMENT 'Nível mais alto concluído: Médio completo, Superior completo (inclui mestrado e doutorado) ou Outros (abaixo do médio completo e superior incompleto)',
  esfera STRING COMMENT 'Só para Servidor estatutário: federal, estadual ou municipal. Vazio nos outros grupos',
  uf STRING COMMENT 'Código IBGE do estado onde a pessoa mora, 2 dígitos (33 é o RJ, 53 o DF)',
  renda_mes INT COMMENT 'Rendimento bruto habitual do trabalho principal, em reais por mês, a preços do trimestre, declarado pelo morador. Vazio para quem recebe só benefícios ou não recebe. O IBGE imputa quem não respondeu, sem marcar quais',
  horas_semana INT COMMENT 'Horas habituais no trabalho principal, por semana, de 1 a 120',
  renda_hora DOUBLE COMMENT 'Rendimento por hora, em reais: renda_mes dividida por (horas_semana x 52 / 12), sem arredondar. Vazio quando renda_mes é vazio',
  peso BIGINT COMMENT 'Quantas pessoas da população o entrevistado representa: V1028 do IBGE arredondado para inteiro. A soma dá o total de pessoas'
) COMMENT 'PNAD Contínua, 4º trimestre de 2025, IBGE. Uma linha por entrevistado ocupado de 14 anos ou mais, nos cinco grupos do bônus. É uma amostra: toda conta precisa usar a coluna peso. Ficam fora domésticos, empregadores, militares, públicos não estatutários e familiares auxiliares';

INSERT OVERWRITE rais_concurso.bonus_pnad.trabalhadores (grupo, escolaridade, esfera, uf, renda_mes, horas_semana, renda_hora, peso)
SELECT grupo, escolaridade, esfera, uf, renda_mes, horas_semana, renda_hora, peso
FROM read_files('/Volumes/rais_concurso/bonus_pnad/arquivos/trabalhadores.parquet', format => 'parquet');
