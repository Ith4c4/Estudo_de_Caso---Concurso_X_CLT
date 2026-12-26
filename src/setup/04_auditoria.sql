-- Colunas sem comentário em bronze, silver e gold. Tem que voltar zero linhas.
-- Só as visões materializadas: o information_schema também lista as tabelas internas do pipeline.
SELECT c.table_schema, c.table_name, c.column_name
FROM rais_concurso.information_schema.columns AS c
JOIN rais_concurso.information_schema.tables AS t USING (table_schema, table_name)
WHERE c.table_schema IN ('bronze', 'silver', 'gold')
  AND t.table_type = 'MATERIALIZED_VIEW'
  AND (c.comment IS NULL OR trim(c.comment) = '')
ORDER BY c.table_schema, c.table_name, c.ordinal_position;
