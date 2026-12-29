"""
Limpeza dos dados brutos: trata valores ausentes, remove outliers e
registros invalidos, e salva a base tratada para a analise.
"""
import pandas as pd
import numpy as np

df = pd.read_csv("dados/rendimento_bruto.csv")
n_inicial = len(df)

# 1) remover linhas sem rendimento ou idade (nao ha nesta base, mas o check
#    fica aqui pois em dados reais do IBGE isso e comum)
df = df.dropna(subset=["rendimento_mensal", "idade", "sexo", "regiao"])

# 2) escolaridade ausente vira categoria explicita "Nao informado" em vez de
#    descartar a linha (perderiamos sinal de renda/regiao/idade a toa)
df["escolaridade"] = df["escolaridade"].fillna("Nao informado")

# 3) remover outliers de rendimento via IQR por grupo (regiao) -- mais robusto
#    que um corte global, pois o patamar de renda varia muito por regiao
def remove_outliers_iqr(grupo, coluna):
    q1, q3 = grupo[coluna].quantile([0.25, 0.75])
    iqr = q3 - q1
    limite_sup = q3 + 3 * iqr  # 3*IQR (mais permissivo que o 1.5 padrao,
    limite_inf = max(q1 - 3 * iqr, 0)  # para nao cortar a cauda normal de renda)
    return grupo[(grupo[coluna] >= limite_inf) & (grupo[coluna] <= limite_sup)]

df = pd.concat(
    [remove_outliers_iqr(grupo, "rendimento_mensal") for _, grupo in df.groupby("regiao")],
    ignore_index=True,
)

# 4) sanity checks
df = df[(df["idade"] >= 14) & (df["idade"] <= 100)]
df = df[df["rendimento_mensal"] > 0]

n_final = len(df)
print(f"Registros: {n_inicial} -> {n_final} ({n_inicial - n_final} removidos, "
      f"{(n_inicial - n_final) / n_inicial:.2%})")

df.to_csv("dados/rendimento_limpo.csv", index=False)
print("Salvo em dados/rendimento_limpo.csv")
