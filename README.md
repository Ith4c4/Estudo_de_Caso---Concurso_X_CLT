# Passar em concurso é ficar bem de vida?

Estudo com os microdados públicos da RAIS comparando salário e tempo no emprego atual de servidores efetivos e de trabalhadores de carteira assinada com a mesma escolaridade. Projeto de aprendizado em Databricks.

**Status:** fase A planejada ([plano](docs/superpowers/plans/2026-12-24-rais-concurso-fase-a.md)). O filtro do RJ 2025 bate com o total oficial de vínculos ativos (4.871.282); os militares são confirmados por duas fontes ([conferência](docs/analises/conferencia-fase-a.md)). O [salário faltando](docs/analises/salario-faltando.md) foi medido. O pipeline bronze → silver → gold roda no Databricks com o arquivo completo do RJ, conferido com o PC. Os [primeiros números](docs/analises/primeira-resposta.md) saíram, com [recortes por idade, tempo de emprego e pós-graduação](docs/analises/idade-tempo-e-pos.md); O dashboard `rais_concurso_dashboard` está publicado no workspace, com os números conferidos com a gold; falta escrever as respostas.

## Perguntas
1. O salário mediano do servidor é maior que o do celetista privado com a mesma escolaridade?
2. Quanto isso muda entre município, estado e União?
3. Quem é servidor está há mais tempo no emprego atual?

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

Os comandos do Databricks CLI usam o perfil `free` (`--profile free`).

### Preparar o PC
Precisa de Python 3.14 e do 7-Zip. Na pasta do projeto, em PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Baixe de `ftp://ftp.mtps.gov.br/pdet/microdados/RAIS/2025/` para `dados/brutos/2025/`: `RAIS_VINC_PUB_MG_ES_RJ.7z` (767 MB) e `RAIS_VINC_PUB_NI.7z` (209 KB). Para conferir a integridade:

```powershell
& "C:\Program Files\7-Zip\7z.exe" t dados\brutos\2025\RAIS_VINC_PUB_MG_ES_RJ.7z
```

O arquivo de 2025 é separado por vírgula, em Latin-1, com ponto decimal. Os nomes reais das colunas estão em `src/ingestao/colunas.py`.

### Rodar os testes
As regras de classificação (`src/pipeline/regras.py`) são testadas no seu PC, com linhas inventadas:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

### Filtrar o RJ
Lê o `.7z` sem descompactar em disco e grava o Parquet em `dados/parquet/`:

```powershell
.\.venv\Scripts\python.exe src\ingestao\filtrar.py --ano 2025 --uf 33 --limite 1000   # teste: parquet\teste
.\.venv\Scripts\python.exe src\ingestao\filtrar.py --ano 2025 --uf 33                 # tudo: parquet\completo
```

### Conferir o RJ
Depois de filtrar tudo, compara a contagem com o total oficial e cruza as duas formas de identificar militares:

```powershell
$env:PYTHONIOENCODING = "utf-8"
.\.venv\Scripts\python.exe src\ingestao\conferencia.py
```

Para ver quem está sem salário e o efeito nas medianas:

```powershell
.\.venv\Scripts\python.exe src\ingestao\sem_salario.py
```

Para idade, tempo de emprego e pós-graduação, salve o dicionário oficial de vínculos (pasta `Layouts` do FTP da RAIS) em `dados\dicionario\layout.xlsx` e rode:

```powershell
.\.venv\Scripts\python.exe src\ingestao\analises_extras.py   # gera docs\analises\idade-tempo-e-pos.md
```

### 1. Criar o catálogo e os schemas
Na pasta do projeto, em PowerShell. O CLI envia um comando SQL por vez, por isso o laço:

```powershell
$sql = (Get-Content src\setup\01_catalogo.sql -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
foreach ($comando in ($sql -split ';' | Where-Object { $_.Trim() })) {
    databricks experimental aitools tools query $comando.Trim() --profile free
    if ($LASTEXITCODE -ne 0) { break }
}
```

### 2. Enviar a amostra para o volume
Gera uma amostra pequena (até 200 vínculos analisados, 20 inativos e 20 abandonados por grupo e esfera), cria o volume e envia. Em PowerShell:

```powershell
.\.venv\Scripts\python.exe src\ingestao\amostra.py
$sql = (Get-Content src\setup\02_volume.sql -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
databricks experimental aitools tools query $sql.Trim().TrimEnd(';') --profile free
$pasta = "dbfs:/Volumes/rais_concurso/bronze/rais_concurso_arquivos/amostra/ano=2025"
databricks fs mkdir $pasta --profile free
databricks fs cp dados\parquet\amostra\ano=2025\vinculos.parquet "$pasta/vinculos.parquet" --overwrite --profile free
```

### 3. Enviar o arquivo completo
O pipeline lê a pasta `completo` (parâmetro `rais.origem`, em `resources/rais_concurso_pipeline.yml`; troque por `amostra` para testar com pouco).

```powershell
$pasta = "dbfs:/Volumes/rais_concurso/bronze/rais_concurso_arquivos/completo/ano=2025"
databricks fs mkdir $pasta --profile free
databricks fs cp dados\parquet\completo\ano=2025\vinculos.parquet "$pasta/vinculos.parquet" --overwrite --profile free
```

### 4. Publicar e rodar o pipeline
O bundle (`databricks.yml` e `resources/`) descreve o pipeline; o código das tabelas está em `src/pipeline/`.

```powershell
databricks bundle validate --strict -t free
databricks bundle deploy -t free
databricks bundle run rais_concurso_pipeline -t free
```

Para comparar o Databricks com o PC (contagens, somas, vazios, regras de qualidade e a gold, sobre o mesmo arquivo (`completo` ou `amostra`)):

```powershell
$env:PYTHONIOENCODING = "utf-8"
.\.venv\Scripts\python.exe src\ingestao\conferir.py completo
.\.venv\Scripts\python.exe src\ingestao\resultados.py   # gera docs\analises\primeira-resposta.md
```

### 5. Dashboard
O `databricks bundle deploy -t free` acima também publica o painel (`src/dashboard/rais_concurso.lvdash.json`), sem credenciais embutidas: quem abre precisa ter permissão nos dados. Os textos, os rótulos das barras e a ordem delas estão escritos no arquivo; para conferir com a gold:

```powershell
$env:PYTHONIOENCODING = "utf-8"
.\.venv\Scripts\python.exe src\ingestao\conferir_dashboard.py
```

As expectations do Databricks contam as reprovações sobre todas as linhas que chegam à silver, inclusive as que outra regra descarta.

## Limitações
- A RAIS não diz quem passou em concurso. O vínculo estatutário é usado como aproximação.
- Cada linha é um vínculo, não uma pessoa.
- Entram os vínculos ativos em 31/12 e não abandonados: o tempo de emprego é o tempo até essa data, não a duração total.
- A comparação mostra a diferença entre grupos, não o efeito de passar em concurso.
- Tempo no emprego atual não é primeiro emprego: "até 36 meses" inclui quem já trabalhava antes, inclusive quem veio de outro cargo público.
- Estabilidade, aposentadoria e FGTS não entram na comparação: ela é só de salário e tempo de emprego.
- Os servidores federais com até 36 meses não são especialmente jovens: idade mediana de 44 anos no superior completo e 46 no médio completo (no privado, 36 no superior). O motivo não foi investigado.
- O salário por hora de mestrado e doutorado é pouco confiável: há muitos professores com poucas horas contratadas (ver [a análise](docs/analises/idade-tempo-e-pos.md)).
- Só cobre o emprego formal.
- Militares, policiais e bombeiros militares ficam em grupo próprio: a nota técnica oficial informa que só 15% dos militares ativos têm remuneração declarada na RAIS 2025. No RJ, entre os vínculos analisados, 55,5% dos militares confirmados têm salário (ver a conferência).
- São militares os vínculos com ocupação militar na CBO e categoria 307 ou 314. Outros 24.579 vínculos do RJ têm a ocupação sem a categoria: ficam no grupo "militar não confirmado", contados e fora das comparações. Podem ser um segundo vínculo, mas isso é hipótese.
- No RJ, 10,1% dos servidores efetivos e 8,1% dos celetistas privados estão sem remuneração em 2025, mais entre os mais velhos. Ficam fora das medianas de salário e entram no tempo de emprego.
- Os 5.748 efetivos cedidos (categoria 410) ficam no grupo "servidor cedido", contados e fora das comparações: têm menos de 10 horas de contrato e podem estar contados também no órgão de origem (hipótese).
- Os contratos intermitentes (60.273 vínculos no RJ) seguem no celetista privado; 57,9% deles estão sem salário.
- Estatais não são tratadas como setor privado e não têm esfera definida pela natureza jurídica.

Os dados não são versionados neste repositório.
