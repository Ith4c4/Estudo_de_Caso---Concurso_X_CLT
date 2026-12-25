"""Compara as tabelas da fase B no Databricks com o PC, sobre as mesmas UFs. Sai com erro se algo divergir.

Argumentos: as UFs carregadas no degrau (ex.: 33). Sem argumento, o Brasil, contra dados/brasil.duckdb.
Precisa do Databricks CLI no PATH (ou em DATABRICKS_CLI) e do perfil free.
"""
import sys

import duckdb

import calcular_b
import conferir
from filtrar import RAIZ

# tabela: colunas que identificam a linha
RESULTADOS = {
    "b0_brasil": ["escolaridade", "esfera"],
    "b1_estados": ["uf", "escolaridade", "tempo_casa"],
    "b2_profissoes": ["profissao", "escolaridade", "esfera", "medida"],
    "b3_desligamentos": ["tempo_casa", "grupo", "esfera", "escolaridade", "contrato", "variante", "grupo_motivo"],
    "b4_cidades": ["faixa", "escolaridade", "tempo_casa"],
}
# fatos e dimensões: comparados por contagens e somas (chave, consulta)
RESUMOS = {
    "fato_vinculos": (["uf"], """SELECT uf, count(*) AS vinculos, count(salario) AS com_salario, sum(salario) AS soma_salario,
        sum(horas) AS soma_horas, count(profissao) AS com_profissao, sum(CASE WHEN ate_36 THEN 1 ELSE 0 END) AS ate_36,
        count(DISTINCT municipio) AS municipios FROM {t} GROUP BY uf"""),
    "fato_desligamentos": (["uf", "motivo_grupo"],
                           "SELECT uf, motivo_grupo, sum(vinculos) AS vinculos FROM {t} GROUP BY uf, motivo_grupo"),
    "dim_municipio": ([], "SELECT count(*) AS linhas, count(DISTINCT faixa) AS faixas FROM {t}"),
}
# números escritos no painel e no README sobre o Rio (superior, até 36 meses)
RIO = {"diferenca_idade": 8, "diferenca_ajustada": 12}  # cidade e idade parecidas; só cidade


def comparar_tabela(nome: str, chaves: list[str], colunas: list[str], pc: list, nuvem: list) -> list[str]:
    def indexar(linhas, lado):
        indice = {}
        for linha in linhas:
            campos = dict(zip(colunas, linha))
            chave = tuple(str(campos[c]) for c in chaves)
            if chave in indice:
                ruins.append(f"{nome} {chave}: chave repetida no {lado}")
            indice[chave] = campos
        return indice

    ruins: list[str] = []
    a, b = indexar(pc, "PC"), indexar(nuvem, "Databricks")
    for chave in sorted(a.keys() | b.keys()):
        if chave not in a or chave not in b:
            ruins.append(f"{nome} {chave}: linha só no {'PC' if chave in a else 'Databricks'}")
            continue
        for coluna in colunas:
            if not conferir.igual(a[chave][coluna], b[chave][coluna]):
                ruins.append(f"{nome} {chave} {coluna}: PC={a[chave][coluna]} Databricks={b[chave][coluna]}")
    return ruins


def na_nuvem(sql: str, colunas: list[str]) -> list[list]:
    # o CLI devolve as colunas em ordem alfabética: os apelidos preservam a ordem
    apelidos = ", ".join(f"c{i:03d}" for i in range(len(colunas)))
    linhas = conferir.no_databricks(f"SELECT * FROM ({sql}) AS t({apelidos})")
    total = int(conferir.no_databricks(f"SELECT count(*) AS n FROM ({sql}) AS t")[0][0])
    if len(linhas) != total:
        raise SystemExit(f"o CLI devolveu {len(linhas)} de {total} linhas: resultado cortado, nada foi conferido")
    return linhas


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ufs = sys.argv[1:]
    if ufs:
        # banco à parte: o nacional, já aprovado, não é tocado
        con = duckdb.connect(str(RAIZ / "dados/conferencia.duckdb"))
        con.execute("SET enable_progress_bar = false")
        calcular_b.calcular(con, conferir.arquivos_brasil(ufs))
    else:
        con = duckdb.connect(str(calcular_b.BANCO), read_only=True)
        calcular_b.criar_dimensao(con)

    consultas = [(nome, chaves, sql) for nome, (chaves, sql) in RESUMOS.items()]
    consultas += [(nome, chaves, "SELECT {colunas} FROM {t}") for nome, chaves in RESULTADOS.items()]
    ruins = []
    for nome, chaves, sql in consultas:
        colunas = [d[0] for d in con.execute(f"DESCRIBE {sql.format(t=nome, colunas='*')}").fetchall()]
        nomes = ", ".join(colunas)
        pc = con.execute(sql.format(t=nome, colunas=nomes)).fetchall()
        nuvem = na_nuvem(sql.format(t=f"rais_concurso.gold.{nome}", colunas=nomes), colunas)
        achados = comparar_tabela(nome, chaves, colunas, pc, nuvem)
        ruins += achados
        print(f"{nome}: PC {len(pc)} | Databricks {len(nuvem)} linhas | {len(achados)} divergências", flush=True)

    if "33" in ufs or not ufs:
        rio = na_nuvem(f"SELECT {', '.join(RIO)} FROM rais_concurso.gold.b1_estados WHERE uf = '33' "
                       "AND escolaridade = 'Superior completo' AND tempo_casa = 'ate_36_meses'", list(RIO))
        for (coluna, escrito), valor in zip(RIO.items(), map(float, rio[0])):
            print(f"Rio, superior até 36 meses, {coluna}: {valor:+.2f}% (escrito: +{escrito}%)")
            if round(valor) != escrito:
                ruins.append(f"o número escrito (+{escrito}%) não é o calculado em {coluna}: {valor}")

    print("\n" + ("DIVERGÊNCIAS:\n" + "\n".join(ruins[:60]) if ruins else "Nenhuma divergência."))
    sys.exit(1 if ruins else 0)


if __name__ == "__main__":
    main()
