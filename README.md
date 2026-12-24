# Passar em concurso é ficar bem de vida?

Estudo com os microdados públicos da RAIS comparando salário e tempo no emprego de servidores e de trabalhadores de carteira assinada com a mesma escolaridade. Projeto de aprendizado em Databricks.

**Status:** fase A em planejamento. Ainda não há resultados.

## Perguntas
1. O salário mediano do servidor é maior que o do celetista privado com a mesma escolaridade?
2. Quanto isso muda entre município, estado e União?
3. Quem é servidor fica mais tempo no emprego?

## Fases
| Fase | Entrega |
|---|---|
| A | RJ, um ano, pipeline completo e dashboard |
| B | Brasil, vários anos |
| C | Comparação agregada com a PNAD Contínua (inclui informais) |

## Arquitetura
RAIS (FTP do PDET) → script local (filtra colunas, gera Parquet) → volume no Unity Catalog → bronze → silver → gold → dashboard AI/BI

## Como rodar
Será preenchido quando a fase A estiver funcionando.

## Limitações
- A RAIS não diz quem passou em concurso. O vínculo estatutário é usado como aproximação.
- Cada linha é um vínculo, não uma pessoa.
- Só cobre o emprego formal.

Os dados não são versionados neste repositório.
