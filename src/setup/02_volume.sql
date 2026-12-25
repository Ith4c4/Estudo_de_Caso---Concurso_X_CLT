-- Volume (pasta de arquivos governada pelo Unity Catalog) que recebe os Parquet enviados do PC
CREATE VOLUME IF NOT EXISTS rais_concurso.bronze.rais_concurso_arquivos
COMMENT 'Arquivos Parquet da RAIS enviados do PC';
