"""
Baixa dados REAIS de rendimento do trabalho direto da API do IBGE (SIDRA),
PNAD Continua trimestral - series agregadas oficiais.

Por que a API do SIDRA e nao os microdados brutos? O IBGE tambem distribui os
microdados completos da PNAD Continua (arquivos de largura fixa, ~200 MB por
trimestre, com mais de 400 variaveis e exigindo o dicionario oficial para
decodificar cada coluna). Para esta analise, as series agregadas que o
proprio IBGE ja calcula e publica via API (SIDRA) sao a fonte mais robusta:
sao os numeros oficiais, atualizados a cada trimestre, sem risco de erro na
leitura manual do layout de colunas dos microdados.

Tabelas SIDRA usadas (variavel 5933 em todas: rendimento medio mensal real,
habitualmente recebido em todos os trabalhos, pessoas de 14 anos ou mais
ocupadas na semana de referencia):
- 5436: por sexo       https://sidra.ibge.gov.br/tabela/5436
- 5437: por grupo de idade  https://sidra.ibge.gov.br/tabela/5437
- 5438: por nivel de instrucao  https://sidra.ibge.gov.br/tabela/5438

Todas as consultas abrangem Brasil e as 5 Grandes Regioes (nivel territorial
N1 + N2) no trimestre mais recente disponivel; a serie por sexo tambem e
baixada para os ultimos 8 trimestres, para mostrar a evolucao no tempo.

Rodar este script de novo baixa os dados mais recentes publicados pelo IBGE
(a cada novo trimestre divulgado, os numeros mudam).
"""
import json
import os
import time
import urllib.request

import pandas as pd

BASE = "https://apisidra.ibge.gov.br/values"
RAW_DIR = "dados"
os.makedirs(RAW_DIR, exist_ok=True)

VARIAVEL = 5933  # rendimento medio mensal real, habitual, todos os trabalhos

TABELAS = {
    "sexo": {"tabela": 5436, "classificacao": 2},
    "idade": {"tabela": 5437, "classificacao": 58},
    "escolaridade": {"tabela": 5438, "classificacao": 1568},
}


def buscar(url, tentativas=3):
    for i in range(tentativas):
        try:
            with urllib.request.urlopen(url, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            if i == tentativas - 1:
                raise
            print(f"  falha ({e}), tentando de novo...")
            time.sleep(2)


def montar_url(tabela, classificacao, periodo):
    periodo_url = periodo.replace(" ", "%20")
    return (
        f"{BASE}/t/{tabela}/n1/1/n2/all/v/{VARIAVEL}"
        f"/p/{periodo_url}/c{classificacao}/all?formato=json"
    )


def registros_para_df(registros, dimensao):
    linhas = registros[1:]  # primeira linha e o cabecalho de metadados
    df = pd.DataFrame(linhas)
    # D1 = regiao/Brasil, D2 = variavel, D3 = trimestre, D4 = categoria da classificacao
    out = pd.DataFrame(
        {
            "dimensao": dimensao,
            "regiao": df["D1N"],
            "trimestre_codigo": df["D3C"],
            "trimestre": df["D3N"],
            "categoria": df["D4N"],
            "rendimento_medio": df["V"],
        }
    )
    return out


def main():
    partes = []

    for dimensao, cfg in TABELAS.items():
        print(f"Baixando serie por {dimensao} (tabela SIDRA {cfg['tabela']})...")
        url = montar_url(cfg["tabela"], cfg["classificacao"], "last 1")
        registros = buscar(url)
        df = registros_para_df(registros, dimensao)
        partes.append(df)
        print(f"  {len(df)} linhas")

    atual = pd.concat(partes, ignore_index=True)
    atual.to_csv(os.path.join(RAW_DIR, "rendimento_atual_bruto.csv"), index=False)
    print(f"Salvo dados/rendimento_atual_bruto.csv ({len(atual)} registros)")

    print("Baixando evolucao temporal por sexo (ultimos 8 trimestres)...")
    url_tendencia = montar_url(TABELAS["sexo"]["tabela"], TABELAS["sexo"]["classificacao"], "last 8")
    registros_tendencia = buscar(url_tendencia)
    tendencia = registros_para_df(registros_tendencia, "sexo")
    tendencia = tendencia[tendencia["regiao"] == "Brasil"]
    tendencia.to_csv(os.path.join(RAW_DIR, "tendencia_sexo_bruto.csv"), index=False)
    print(f"Salvo dados/tendencia_sexo_bruto.csv ({len(tendencia)} registros)")


if __name__ == "__main__":
    main()
