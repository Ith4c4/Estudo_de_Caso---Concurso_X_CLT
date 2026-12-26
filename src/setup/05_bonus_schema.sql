-- Bônus com a PNAD Contínua: schema separado das camadas da RAIS e volume que recebe o Parquet enviado do PC.
-- Pode rodar mais de uma vez: o que já existe é mantido.

CREATE SCHEMA IF NOT EXISTS rais_concurso.bonus_pnad
COMMENT 'Bônus: quem trabalha sem carteira ou por conta própria, com a PNAD Contínua do IBGE. Fora do pipeline da RAIS';

CREATE VOLUME IF NOT EXISTS rais_concurso.bonus_pnad.arquivos
COMMENT 'Parquet da PNAD Contínua enviado do PC';
