"""
Analise estatistica descritiva e geracao dos graficos comparando rendimento
por faixa etaria, genero e regiao.
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 130

df = pd.read_csv("dados/rendimento_limpo.csv")
ORDEM_FAIXA = ["18-24", "25-34", "35-44", "45-59", "60+"]
ORDEM_REGIAO = ["Norte", "Nordeste", "Centro-Oeste", "Sul", "Sudeste"]
df["faixa_etaria"] = pd.Categorical(df["faixa_etaria"], categories=ORDEM_FAIXA, ordered=True)
df["regiao"] = pd.Categorical(df["regiao"], categories=ORDEM_REGIAO, ordered=True)

relatorio = []


def log(titulo, obj):
    relatorio.append(f"\n## {titulo}\n")
    relatorio.append(obj.to_string())
    relatorio.append("\n")


# ---------- 1) estatisticas descritivas gerais ----------
desc_geral = df["rendimento_mensal"].describe().round(2)
log("Estatisticas descritivas gerais (rendimento mensal, R$)", desc_geral)

# ---------- 2) rendimento por genero ----------
por_genero = df.groupby("sexo")["rendimento_mensal"].agg(["mean", "median", "std", "count"]).round(2)
log("Rendimento por genero", por_genero)
gap = 1 - por_genero.loc["Mulher", "mean"] / por_genero.loc["Homem", "mean"]
relatorio.append(f"\nGap salarial de genero (media): mulheres ganham {gap:.1%} a menos que homens.\n")

fig, ax = plt.subplots(figsize=(6, 5))
sns.barplot(data=df, x="sexo", y="rendimento_mensal", hue="sexo", ax=ax, legend=False, errorbar=("ci", 95))
ax.set_title("Rendimento medio mensal por genero")
ax.set_xlabel("")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/01_rendimento_por_genero.png")
plt.close(fig)

# ---------- 3) rendimento por faixa etaria ----------
por_idade = df.groupby("faixa_etaria", observed=True)["rendimento_mensal"].agg(["mean", "median", "count"]).round(2)
log("Rendimento por faixa etaria", por_idade)

fig, ax = plt.subplots(figsize=(7, 5))
sns.barplot(data=df, x="faixa_etaria", y="rendimento_mensal", order=ORDEM_FAIXA,
            hue="faixa_etaria", legend=False, ax=ax, errorbar=("ci", 95))
ax.set_title("Rendimento medio mensal por faixa etaria")
ax.set_xlabel("Faixa etaria")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/02_rendimento_por_idade.png")
plt.close(fig)

# ---------- 4) rendimento por regiao ----------
por_regiao = df.groupby("regiao", observed=True)["rendimento_mensal"].agg(["mean", "median", "count"]).round(2)
log("Rendimento por regiao", por_regiao)

fig, ax = plt.subplots(figsize=(7, 5))
sns.barplot(data=df, x="regiao", y="rendimento_mensal", order=ORDEM_REGIAO,
            hue="regiao", legend=False, ax=ax, errorbar=("ci", 95))
ax.set_title("Rendimento medio mensal por regiao")
ax.set_xlabel("Regiao")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/03_rendimento_por_regiao.png")
plt.close(fig)

# ---------- 5) genero x regiao (gap regional) ----------
genero_regiao = df.groupby(["regiao", "sexo"], observed=True)["rendimento_mensal"].mean().unstack().round(2)
genero_regiao["gap_%"] = (1 - genero_regiao["Mulher"] / genero_regiao["Homem"]).mul(100).round(1)
log("Rendimento medio por regiao e genero (com gap %)", genero_regiao)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=df, x="regiao", y="rendimento_mensal", hue="sexo", order=ORDEM_REGIAO, ax=ax, errorbar=None)
ax.set_title("Rendimento medio por regiao, segmentado por genero")
ax.set_xlabel("Regiao")
ax.set_ylabel("Rendimento mensal (R$)")
ax.legend(title="Genero")
fig.tight_layout()
fig.savefig("graficos/04_genero_por_regiao.png")
plt.close(fig)

# ---------- 6) genero x faixa etaria ----------
genero_idade = df.groupby(["faixa_etaria", "sexo"], observed=True)["rendimento_mensal"].mean().unstack().round(2)
log("Rendimento medio por faixa etaria e genero", genero_idade)

fig, ax = plt.subplots(figsize=(8, 5))
sns.lineplot(data=df.groupby(["faixa_etaria", "sexo"], observed=True)["rendimento_mensal"].mean().reset_index(),
             x="faixa_etaria", y="rendimento_mensal", hue="sexo", marker="o", ax=ax)
ax.set_title("Evolucao do rendimento medio por idade, segmentado por genero")
ax.set_xlabel("Faixa etaria")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/05_genero_por_idade.png")
plt.close(fig)

# ---------- 7) distribuicao geral (histograma) ----------
fig, ax = plt.subplots(figsize=(7, 5))
sns.histplot(df["rendimento_mensal"], bins=50, kde=True, ax=ax)
ax.set_title("Distribuicao do rendimento mensal")
ax.set_xlabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/06_distribuicao_rendimento.png")
plt.close(fig)

# ---------- 8) rendimento por escolaridade ----------
ordem_esc = ["Nao informado", "Fundamental", "Medio", "Superior", "Pos-graduacao"]
por_esc = df.groupby("escolaridade", observed=True)["rendimento_mensal"].agg(["mean", "median", "count"]).round(2)
log("Rendimento por escolaridade", por_esc)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=df, x="escolaridade", y="rendimento_mensal", order=[o for o in ordem_esc if o in df["escolaridade"].unique()],
            hue="escolaridade", legend=False, ax=ax, errorbar=("ci", 95))
ax.set_title("Rendimento medio mensal por escolaridade")
ax.set_xlabel("Escolaridade")
ax.set_ylabel("Rendimento mensal (R$)")
plt.xticks(rotation=20)
fig.tight_layout()
fig.savefig("graficos/07_rendimento_por_escolaridade.png")
plt.close(fig)

with open("relatorio_estatisticas.md", "w", encoding="utf-8") as f:
    f.write("# Relatorio de estatisticas descritivas\n")
    f.write("".join(relatorio))

print("Analise concluida. Graficos em graficos/, relatorio em relatorio_estatisticas.md")
