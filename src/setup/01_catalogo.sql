-- Cria o catálogo do projeto e um schema para cada camada de dados.
-- Pode rodar mais de uma vez: o que já existe é mantido.

CREATE CATALOG IF NOT EXISTS rais_concurso
COMMENT 'Passar em concurso é ficar bem de vida? Estudo com a RAIS';

CREATE SCHEMA IF NOT EXISTS rais_concurso.bronze
COMMENT 'Dado como chegou da coleta, já filtrado por UF e colunas';

CREATE SCHEMA IF NOT EXISTS rais_concurso.silver
COMMENT 'Dado limpo, padronizado e classificado nos grupos';

CREATE SCHEMA IF NOT EXISTS rais_concurso.gold
COMMENT 'Dado agregado que responde às perguntas';
