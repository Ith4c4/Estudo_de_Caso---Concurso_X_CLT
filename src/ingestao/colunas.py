"""Formato do arquivo de vínculos da RAIS 2025, conferido no próprio arquivo."""

SEPARADOR = ","
CODIFICACAO = "latin1"
DECIMAL = "."

# nome interno -> nome real no cabeçalho
COLUNAS = {
    "municipio": "Município - Código",
    "tipo_vinculo": "Tipo Vínculo - Código",
    "natureza": "Natureza Jurídica - Código",
    "cbo": "CBO 2002 Ocupação - Código",
    "escolaridade": "Escolaridade Após 2005 - Código",
    "rem_media": "Vl Rem Média Nom",
    "horas": "Qtd Hora Contr",
    "tempo_meses": "Tempo Emprego",
    "ativo_3112": "Ind Vínculo Ativo 31/12 - Código",
    "idade": "Idade",
    "vinculo_abandonado": "Ind Vínculo Abandonado - Código",
    "categoria": "Categoria Trabalhador - Código",
    "motivo": "Motivo Desligamento - Código",
    "mes_admissao": "Mês Admissão - Código",
    "mes_desligamento": "Mês Desligamento - Código",
    "tipo_admissao": "Tipo Admissão Trabalhador - Código",
    "sexo": "Sexo - Código",
    "raca": "Raça Cor - Código",
}
