"""
Limpeza dos dados brutos baixados da API do IBGE (SIDRA): trata valores
ausentes/sigilosos, remove a categoria agregada "Total" (mantida apenas para
conferencia) e organiza regioes/categorias em uma ordem estavel para os
graficos.
"""
import numpy as np
import pandas as pd

ORDEM_REGIAO = ["Brasil", "Norte", "Nordeste", "Centro-Oeste", "Sul", "Sudeste"]
ORDEM_IDADE = ["14 a 17 anos", "18 a 24 anos", "25 a 39 anos", "40 a 59 anos", "60 anos ou mais"]
ORDEM_ESCOLARIDADE = [
    "Sem instrução e menos de 1 ano de estudo",
    "Ensino fundamental incompleto ou equivalente",
    "Ensino fundamental completo ou equivalente",
    "Ensino médio incompleto ou equivalente",
    "Ensino médio completo ou equivalente",
    "Ensino superior incompleto ou equivalente",
    "Ensino superior completo ou equivalente",
    "Não determinado",
]


def limpar_valor(serie):
    # a API do IBGE usa "..." (nao se aplica) e "-" (dado sigiloso/inexistente)
    # para celulas sem numero
    return pd.to_numeric(serie.replace({"...": np.nan, "-": np.nan, "X": np.nan}))


def main():
    df = pd.read_csv("dados/rendimento_atual_bruto.csv", dtype=str)
    n_inicial = len(df)

    df["rendimento_medio"] = limpar_valor(df["rendimento_medio"])
    df = df.dropna(subset=["rendimento_medio"])

    # a categoria "Total" de cada dimensao e o proprio agregado (ja coberto
    # pela analise geral por regiao) -- removida para nao duplicar nos graficos
    # de "rendimento por categoria dentro da dimensao"
    df = df[df["categoria"] != "Total"].copy()

    df["regiao"] = pd.Categorical(df["regiao"], categories=ORDEM_REGIAO, ordered=True)

    ordem_por_dimensao = {
        "idade": ORDEM_IDADE,
        "escolaridade": ORDEM_ESCOLARIDADE,
    }
    for dimensao, ordem in ordem_por_dimensao.items():
        mask = df["dimensao"] == dimensao
        df.loc[mask, "categoria"] = pd.Categorical(
            df.loc[mask, "categoria"], categories=ordem, ordered=True
        )

    n_final = len(df)
    print(f"Registros: {n_inicial} -> {n_final} ({n_inicial - n_final} removidos: "
          f"linhas sigilosas/sem dado ou categoria 'Total')")

    df.to_csv("dados/rendimento_limpo.csv", index=False)
    print("Salvo em dados/rendimento_limpo.csv")

    tendencia = pd.read_csv("dados/tendencia_sexo_bruto.csv", dtype=str)
    tendencia["rendimento_medio"] = limpar_valor(tendencia["rendimento_medio"])
    tendencia = tendencia.dropna(subset=["rendimento_medio"])
    tendencia = tendencia[tendencia["categoria"] != "Total"]
    tendencia = tendencia.sort_values("trimestre_codigo")
    tendencia.to_csv("dados/tendencia_sexo_limpa.csv", index=False)
    print(f"Salvo em dados/tendencia_sexo_limpa.csv ({len(tendencia)} registros)")


if __name__ == "__main__":
    main()
