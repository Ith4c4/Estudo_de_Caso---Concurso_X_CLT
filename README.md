# Passar em concurso é ficar bem de vida?

**Depende de qual concurso.** Com superior completo e até 3 anos no emprego, o servidor federal ganha 261% a mais que o empregado privado,
o estadual 72% a mais e o municipal, 2% a menos.
Comparando cidades e idades parecidas, o municipal passa a +8% ([fase B](docs/analises/fase-b-resultados.md)); só com cidades de tamanho parecido, +12%. O -2% é a conta direta, que mistura cidades grandes e pequenas e idades diferentes.
E 66% desses novos servidores são municipais.

![Primeira página do painel](docs/imagens/dashboard.png)

*A imagem é de antes da fase B. O painel agora abre em **Brasil**, seguido de **Estados**, **Rio: a exceção**, **Rio: por que muda**, **Profissões**, **Por hora**, **Demissões**, **Cidades** e **Como ler**.*

Estudo com os microdados públicos da RAIS 2025 (Ministério do Trabalho e Emprego), no estado do Rio de Janeiro. Compara servidores efetivos com trabalhadores CLT de empresas privadas. Projeto de aprendizado em Databricks.

**Como ler os números:** "salário" é a mediana mensal (metade ganha menos, metade ganha mais). Cada linha da RAIS é um **vínculo** de emprego, não uma pessoa.

## As três respostas

### 1. O servidor ganha mais que o CLT privado com a mesma escolaridade?
**Sim, em todos os níveis de escolaridade**, comparando a mediana mensal de todos os vínculos. O mestrado tem exceção, explicada abaixo.

| Escolaridade | Servidor | CLT privado | Diferença | Vínculos (servidor / privado) |
|---|---|---|---|---|
| Todas, misturadas | R$ 5.938 | R$ 2.283 | +160% | 545.128 / 3.547.678 |
| Médio completo | R$ 4.335 | R$ 2.092 | +107% | 124.629 / 1.992.626 |
| Superior completo | R$ 6.564 | R$ 4.208 | +56% | 338.965 / 724.857 |

Duas ressalvas: a vantagem encolhe quando se compara gente parecida (+160% vira +56% no superior); e, **por hora** contratada, mestres ganham 24% menos no serviço público e doutores, 1% menos. Muitos professores privados têm poucas horas contratadas. Olhando só quem tem 30 horas ou mais, o doutorado volta a favor do servidor (+31% por hora), mas o **mestrado não**: o servidor ganha 9% menos por hora e 16% menos por mês ([análise](docs/analises/idade-tempo-e-pos.md)).

### 2. Quanto muda entre município, estado e União?
**Muito.** Com superior completo, contra o CLT privado:

| Esfera | Todos os servidores | Vínculos | Só até 36 meses no emprego | Vínculos |
|---|---|---|---|---|
| Municipal | +31% | 174.898 | -2% | 26.614 |
| Estadual | +52% | 110.152 | +72% | 7.488 |
| Federal | +276% | 53.915 | +261% | 6.226 |
| *CLT privado (referência)* | R$ 4.208 | 724.857 | R$ 3.652 | 411.124 |

### 3. O servidor está há mais tempo no emprego?
**Sim.** A mediana é de 15,6 anos entre servidores (545.128 vínculos) e de 2 anos entre CLT privados (3.547.678). Por esfera: 14,0 anos no município, 18,6 no estado e 16,3 na União.

Tabelas completas: [primeiros números](docs/analises/primeira-resposta.md).

## O caminho dos dados

```
RAIS (FTP do governo)          arquivo .7z com MG, ES e RJ
        │
        ▼
PC: filtrar.py                 fica só o RJ e as colunas usadas, em Parquet (120 MB)
        │  upload
        ▼
Volume no Unity Catalog        guarda o arquivo no Databricks
        │
        ▼
bronze.vinculos                cópia fiel, sem mexer       6.897.057 linhas
        │
        ▼
silver.vinculos                classifica (grupo, esfera,  4.871.282 linhas
        │                      escolaridade) e tira quem
        │                      não entra, contando quantos
        ▼
gold.indicadores               contagens e medianas        683 linhas
        │                      prontas por recorte
        ▼
Dashboard AI/BI                só lê a gold
```

As regras de classificação estão em um só arquivo, [regras.py](src/pipeline/regras.py), usado igual no PC (DuckDB) e no Databricks (Spark).

## Decisões que mudaram o resultado

- **Militares (219.925):** só conta como militar quem tem ocupação militar **e** categoria militar. Outros 24.579 têm a ocupação sem a categoria (10% de diferença entre as duas fontes). Ficaram em grupo próprio, fora das comparações. Se fossem tratados como servidores, a mediana do servidor cairia de R$ 5.926 para R$ 5.825, e os sem salário subiriam de 10,1% para 12,5% ([conferência](docs/analises/conferencia-fase-a.md); valores de antes de separar os cedidos).
- **Servidores cedidos (5.748):** quem está cedido a outro órgão tem menos de 10 horas de contrato e pode estar contado também no órgão de origem (hipótese). Saíram da comparação; o efeito na mediana é pequeno, de R$ 5.926 para R$ 5.938.
- **Estatais e outros CLT do setor público (145.053):** não são "privado". Ganham em mediana R$ 6.501; se fossem somados ao privado, a mediana dele subiria de R$ 2.283 para R$ 2.333 (no superior completo, de R$ 4.208 para R$ 4.473). Podem ter feito concurso, mas também não entram em "servidor": ficam à parte.
- **Vínculos abandonados (63.722):** constam como ativos, mas sem desligamento, sem salário no ano e com a empresa não ativa na Receita. Saem pela regra oficial da RAIS; sem isso a contagem não bate com o total publicado.
- **Até 36 meses no emprego:** é o recorte mais próximo de "acabou de passar". Muda a resposta: no município, com superior completo, a vantagem de +31% vira -2%.

## Como conferi

1. **Total oficial:** 6.897.057 linhas do RJ, menos 1.962.053 inativas em 31/12, menos 63.722 abandonadas, dá **4.871.282**, igual à Tabela 2 oficial da RAIS 2025.
2. **PC x Databricks:** o mesmo arquivo passa pelas mesmas regras nos dois lugares. Contagens, somas, vazios, regras de qualidade e as 683 linhas da gold são comparados um a um ([conferir.py](src/ingestao/conferir.py)), sem divergência.
3. **Dashboard:** nas páginas, salários, diferenças, destaques, tempos, contagens e percentuais sem salário, inclusive os escritos à mão nos textos, são comparados com o calculado no PC (as páginas da fase B, com o `calcular_b.py`). Ficam fora as idades medianas (vêm da análise no PC) e o salário mínimo (vem do decreto) ([conferir_dashboard.py](src/ingestao/conferir_dashboard.py)).
4. **Testes:** 272 testes automatizados das regras, do filtro e do painel, com linhas inventadas (`pytest`). Um deles lê o dicionário oficial e é pulado enquanto ele não é baixado.

## Limitações

- A RAIS não diz quem passou em concurso. O vínculo estatutário efetivo é usado como aproximação.
- A comparação mostra diferença entre grupos, não o efeito de passar em concurso.
- Tempo no emprego atual não é primeiro emprego: "até 36 meses" inclui quem já trabalhava antes, inclusive em outro cargo público.
- Estabilidade, aposentadoria e FGTS não entram: a comparação é só de salário e tempo de emprego.
- Os servidores federais com até 36 meses não são especialmente jovens: idade mediana de 44 anos no superior completo e 46 no médio completo (no privado, 36 no superior). O motivo não foi investigado.
- Salário é a remuneração média do ano, em valor nominal, como a RAIS informa.
- 9,7% dos servidores e 8,1% dos CLT privados estão sem remuneração informada. Ficam fora das medianas de salário e entram no tempo de emprego ([análise](docs/analises/salario-faltando.md)).
- Só 55,5% dos militares confirmados do RJ têm salário na base; mais um motivo para não compará-los.
- Os contratos intermitentes (60.273) seguem no CLT privado; 57,9% deles estão sem salário.
- O salário por hora de mestrado e doutorado é pouco confiável: há muitos professores com poucas horas contratadas.
- Um estado, um ano, só emprego formal.

## Como rodar

Comandos em PowerShell. Precisa de Git, [Python 3.14](https://www.python.org/downloads/), [7-Zip](https://www.7-zip.org/) e cerca de 1,5 GB livre. Os dados não vêm no repositório.

Copie cada bloco inteiro, do `& {` ao `}`: se um comando falhar, a mensagem aparece e os seguintes do bloco não rodam. Só passe ao bloco seguinte se o anterior terminar sem erro.

### Parte 1: no seu PC

Preparar o ambiente e rodar os testes:

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    git clone https://github.com/Ith4c4/rais-concurso.git; Parar-SeFalhou
    cd rais-concurso
    py -3.14 -m venv .venv; Parar-SeFalhou
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt; Parar-SeFalhou
    .\.venv\Scripts\python.exe -m pytest; Parar-SeFalhou
}
```

Baixar os dados oficiais (767 MB) e o dicionário:

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    $ftp = "ftp://ftp.mtps.gov.br/pdet/microdados/RAIS"
    curl.exe --create-dirs -o dados\brutos\2025\RAIS_VINC_PUB_MG_ES_RJ.7z "$ftp/2025/RAIS_VINC_PUB_MG_ES_RJ.7z"; Parar-SeFalhou
    curl.exe --create-dirs -o dados\dicionario\layout.xlsx "$ftp/Layouts/v%EDnculos/RAIS_vinculos_layout2023a2025.xlsx"; Parar-SeFalhou
    & "C:\Program Files\7-Zip\7z.exe" t dados\brutos\2025\RAIS_VINC_PUB_MG_ES_RJ.7z; Parar-SeFalhou   # confere o download
}
```

Filtrar o RJ e conferir. Se o 7-Zip estiver em outra pasta, informe o caminho do `7z.exe` em `$env:SEVENZIP`.

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    $env:PYTHONIOENCODING = "utf-8"
    .\.venv\Scripts\python.exe src\ingestao\filtrar.py --ano 2025 --uf 33; Parar-SeFalhou   # gera dados\parquet\completo
    .\.venv\Scripts\python.exe src\ingestao\conferencia.py; Parar-SeFalhou   # total oficial e militares
    .\.venv\Scripts\python.exe src\ingestao\sem_salario.py; Parar-SeFalhou   # quem está sem salário
    .\.venv\Scripts\python.exe src\ingestao\analises_extras.py; Parar-SeFalhou   # idade, tempo de emprego, mestres e doutores
}
```

`conferencia.py` só imprime: o total analisado deve ser 4.871.282, com diferença zero para o oficial. `analises_extras.py` regrava `docs\analises\idade-tempo-e-pos.md`; se `git diff` não mostrar mudança, você chegou ao mesmo resultado.

### Parte 2: no Databricks

Precisa de uma conta (a Free Edition basta) e do [Databricks CLI](https://docs.databricks.com/dev-tools/cli/install). Os comandos usam um perfil chamado `free`.

**Antes, troque pelos seus dados:** o endereço do workspace em [databricks.yml](databricks.yml) e o `warehouse_id` em [rais_concurso_dashboard.yml](resources/rais_concurso_dashboard.yml) (`databricks warehouses list --profile free`).

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    databricks auth login --host https://SEU-WORKSPACE.cloud.databricks.com --profile free; Parar-SeFalhou

    # catálogo, schemas e volume (o CLI envia um comando SQL por vez)
    foreach ($arquivo in "src\setup\01_catalogo.sql", "src\setup\02_volume.sql") {
        $sql = (Get-Content $arquivo -Encoding UTF8 | Where-Object { $_ -notmatch '^\s*--' }) -join "`n"
        foreach ($comando in ($sql -split ';' | Where-Object { $_.Trim() })) {
            databricks experimental aitools tools query $comando.Trim() --profile free; Parar-SeFalhou
        }
    }

    # o pipeline lê um arquivo por UF e a tabela de municípios do IBGE
    New-Item -ItemType Directory -Force dados\parquet\brasil\ano=2025 | Out-Null
    Copy-Item dados\parquet\completo\ano=2025\vinculos.parquet dados\parquet\brasil\ano=2025\vinculos_33_MG_ES_RJ.parquet
    $ibge = "https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.ods"
    curl.exe --create-dirs -o dados\brutos\ibge\estimativa_dou_2025.ods $ibge; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\populacao.py; Parar-SeFalhou

    # enviar o RJ e os municípios
    $volume = "dbfs:/Volumes/rais_concurso/bronze/rais_concurso_arquivos"
    databricks fs mkdir "$volume/brasil/ano=2025" --profile free; Parar-SeFalhou
    databricks fs mkdir "$volume/dimensoes" --profile free; Parar-SeFalhou
    databricks fs cp dados\parquet\brasil\ano=2025\vinculos_33_MG_ES_RJ.parquet "$volume/brasil/ano=2025/vinculos_33_MG_ES_RJ.parquet" --overwrite --profile free; Parar-SeFalhou
    databricks fs cp dados\parquet\dimensoes\dim_municipio.parquet "$volume/dimensoes/dim_municipio.parquet" --overwrite --profile free; Parar-SeFalhou

    # publicar o pipeline e o dashboard, e rodar o pipeline
    databricks bundle validate --strict -t free; Parar-SeFalhou
    databricks bundle deploy -t free; Parar-SeFalhou
    databricks bundle run rais_concurso_pipeline -t free; Parar-SeFalhou
}
```

Conferir o resultado contra o PC:

```powershell
& {
    $ErrorActionPreference = "Stop"
    function Parar-SeFalhou { if ($LASTEXITCODE) { throw "Parou: o comando acima falhou (código $LASTEXITCODE)." } }

    .\.venv\Scripts\python.exe src\ingestao\conferir.py brasil 33; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir_b.py 33; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\conferir_dashboard.py; Parar-SeFalhou
    .\.venv\Scripts\python.exe src\ingestao\resultados.py; Parar-SeFalhou   # regrava docs\analises\primeira-resposta.md
}
```

O painel é publicado sem credenciais embutidas: quem abre precisa de permissão nos dados. Para testar o pipeline com pouco dado, `src\ingestao\amostra.py` gera uma amostra; envie-a para a pasta `amostra` do volume e aponte `rais.origem` para ela em [rais_concurso_pipeline.yml](resources/rais_concurso_pipeline.yml).

As expectations do Databricks contam as reprovações sobre todas as linhas que chegam à silver, inclusive as que outra regra descarta.

## O que eu aprendi

- Arquitetura em camadas (bronze, silver, gold):
- Unity Catalog e volumes:
- Lakeflow Declarative Pipelines e expectations:
- Bundles e dashboard AI/BI:
- Conferir um resultado antes de acreditar nele:
- O que os dados me fizeram mudar de ideia:
- O que eu faria diferente:

## Próximas fases

| Fase | Entrega |
|---|---|
| A (concluída, `v1.0`) | RJ, RAIS 2025, pipeline completo e dashboard |
| B (em andamento) | Brasil, RAIS 2025, com perguntas novas ([desenho](docs/superpowers/specs/2026-12-25-rais-concurso-fase-b-design.md), [plano](docs/superpowers/plans/2026-12-25-rais-concurso-fase-b.md)) |
| C | Comparação agregada com a PNAD Contínua (inclui informais) |

Para o Brasil, o filtro grava um Parquet por UF: `python src/ingestao/filtrar.py --ano 2025 --regiao SUL`, com o arquivo da região (FTP do governo) em `dados/brutos/2025/`. O Brasil são sete arquivos (3,8 GB compactados, 1,5 GB em Parquet). `python src/ingestao/conferir_uf.py` compara os vínculos analisados de cada UF com a Tabela 5 do sumário executivo: as 27 UFs e os 3.065 sem município batem, total de 59.970.945. `python src/ingestao/populacao.py` cria a tabela de municípios com a [população estimada de 2025 do IBGE](https://ftp.ibge.gov.br/Estimativas_de_Populacao/Estimativas_2025/estimativa_dou_2025.ods) (arquivo de 01/09/2025, salvo em `dados/brutos/ibge/`): 5.571 municípios, todos os da RAIS com par. `python src/ingestao/medir_brasil.py` gera as [medições do Brasil](docs/analises/fase-b-medicoes.md), com a [leitura delas](docs/analises/fase-b-leitura-medicoes.md). `python src/ingestao/calcular_b.py` calcula as quatro perguntas no PC (cerca de 30 minutos) e `python src/ingestao/resultados_b.py` grava os [resultados](docs/analises/fase-b-resultados.md), que ainda não estão no painel.

Para levar mais estados ao Databricks, envie os Parquet deles para a mesma pasta `brasil/ano=2025` do volume, rode o pipeline uma vez e passe as UFs carregadas aos conferidores, por exemplo `conferir.py brasil 33 13` e `conferir_b.py 33 13`. Com o Brasil inteiro (os 28 arquivos, um por UF mais o `NI`), os dois vão sem UF nenhuma: `conferir.py brasil` e `conferir_b.py`, este contra o `calcular_b.py` feito no PC; o pipeline levou 16 minutos na Free Edition.

Termos usados no projeto: [glossário](CONTEXT.md).
