"""
Analise estatistica descritiva e geracao dos graficos a partir dos dados reais
de rendimento do trabalho (IBGE/PNAD Continua, via API SIDRA).
"""
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 130

df = pd.read_csv("dados/rendimento_limpo.csv")
tendencia = pd.read_csv("dados/tendencia_sexo_limpa.csv")

ORDEM_REGIAO = ["Norte", "Nordeste", "Centro-Oeste", "Sul", "Sudeste"]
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

trimestre_mais_recente = df["trimestre"].iloc[0]
relatorio = [f"\nTrimestre de referencia: {trimestre_mais_recente} (ultimo divulgado pelo IBGE)\n"]


def log(titulo, obj):
    relatorio.append(f"\n## {titulo}\n")
    relatorio.append(obj.to_string())
    relatorio.append("\n")


# ---------- 1) rendimento por genero (Brasil) ----------
sexo_brasil = df[(df["dimensao"] == "sexo") & (df["regiao"] == "Brasil")]
log("Rendimento medio mensal por genero - Brasil (R$)", sexo_brasil.set_index("categoria")["rendimento_medio"])
gap_brasil = 1 - (
    sexo_brasil.set_index("categoria").loc["Mulheres", "rendimento_medio"]
    / sexo_brasil.set_index("categoria").loc["Homens", "rendimento_medio"]
)
relatorio.append(f"\nGap salarial de genero (Brasil): mulheres ganham {gap_brasil:.1%} a menos que homens.\n")

fig, ax = plt.subplots(figsize=(6, 5))
sns.barplot(data=sexo_brasil, x="categoria", y="rendimento_medio", hue="categoria", ax=ax, legend=False)
ax.set_title("Rendimento médio mensal por gênero — Brasil")
ax.set_xlabel("")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/01_rendimento_por_genero.png")
plt.close(fig)

# ---------- 2) rendimento por faixa etaria (Brasil) ----------
idade_brasil = df[(df["dimensao"] == "idade") & (df["regiao"] == "Brasil")].copy()
idade_brasil["categoria"] = pd.Categorical(idade_brasil["categoria"], categories=ORDEM_IDADE, ordered=True)
idade_brasil = idade_brasil.sort_values("categoria")
log("Rendimento medio mensal por faixa etaria - Brasil (R$)", idade_brasil.set_index("categoria")["rendimento_medio"])

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=idade_brasil, x="categoria", y="rendimento_medio", order=ORDEM_IDADE,
            hue="categoria", legend=False, ax=ax)
ax.set_title("Rendimento médio mensal por faixa etária — Brasil")
ax.set_xlabel("Faixa etária")
ax.set_ylabel("Rendimento mensal (R$)")
plt.xticks(rotation=15)
fig.tight_layout()
fig.savefig("graficos/02_rendimento_por_idade.png")
plt.close(fig)

# ---------- 3) rendimento por regiao (total, sexo="Homens"+"Mulheres" combinados via tabela de sexo) ----------
regiao_sexo = df[(df["dimensao"] == "sexo") & (df["regiao"] != "Brasil")].copy()
por_regiao = regiao_sexo.groupby("regiao", observed=True)["rendimento_medio"].mean().round(2)
por_regiao = por_regiao.reindex(ORDEM_REGIAO)
log("Rendimento medio mensal por regiao - media simples homens/mulheres (R$)", por_regiao)

fig, ax = plt.subplots(figsize=(8, 5))
sns.barplot(data=regiao_sexo, x="regiao", y="rendimento_medio", order=ORDEM_REGIAO,
            hue="regiao", legend=False, ax=ax, errorbar=None)
ax.set_title("Rendimento médio mensal por região")
ax.set_xlabel("Região")
ax.set_ylabel("Rendimento mensal (R$)")
fig.tight_layout()
fig.savefig("graficos/03_rendimento_por_regiao.png")
plt.close(fig)

# ---------- 4) genero x regiao (gap regional) ----------
genero_regiao = regiao_sexo.pivot(index="regiao", columns="categoria", values="rendimento_medio")
genero_regiao = genero_regiao.reindex(ORDEM_REGIAO)
genero_regiao["gap_%"] = (1 - genero_regiao["Mulheres"] / genero_regiao["Homens"]).mul(100).round(1)
log("Rendimento medio por regiao e genero, com gap % (R$)", genero_regiao.round(2))

fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=regiao_sexo, x="regiao", y="rendimento_medio", hue="categoria", order=ORDEM_REGIAO, ax=ax)
ax.set_title("Rendimento médio por região, segmentado por gênero")
ax.set_xlabel("Região")
ax.set_ylabel("Rendimento mensal (R$)")
ax.legend(title="Gênero")
fig.tight_layout()
fig.savefig("graficos/04_genero_por_regiao.png")
plt.close(fig)

# ---------- 5) evolucao temporal do rendimento por genero (ultimos 8 trimestres, Brasil) ----------
log(
    "Evolucao do rendimento medio por genero - Brasil, ultimos trimestres (R$)",
    tendencia.pivot(index="trimestre", columns="categoria", values="rendimento_medio"),
)

fig, ax = plt.subplots(figsize=(9, 5))
sns.lineplot(data=tendencia, x="trimestre", y="rendimento_medio", hue="categoria", marker="o", ax=ax)
ax.set_title("Evolução do rendimento médio mensal por gênero — Brasil")
ax.set_xlabel("Trimestre")
ax.set_ylabel("Rendimento mensal (R$)")
ax.legend(title="Gênero")
plt.xticks(rotation=30, ha="right")
fig.tight_layout()
fig.savefig("graficos/05_evolucao_genero.png")
plt.close(fig)

# ---------- 6) rendimento por escolaridade (Brasil) ----------
esc_brasil = df[(df["dimensao"] == "escolaridade") & (df["regiao"] == "Brasil")].copy()
esc_brasil["categoria"] = pd.Categorical(esc_brasil["categoria"], categories=ORDEM_ESCOLARIDADE, ordered=True)
esc_brasil = esc_brasil.sort_values("categoria")
log("Rendimento medio mensal por escolaridade - Brasil (R$)", esc_brasil.set_index("categoria")["rendimento_medio"])

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=esc_brasil, x="categoria", y="rendimento_medio",
            order=[c for c in ORDEM_ESCOLARIDADE if c in esc_brasil["categoria"].values],
            hue="categoria", legend=False, ax=ax)
ax.set_title("Rendimento médio mensal por nível de instrução — Brasil")
ax.set_xlabel("")
ax.set_ylabel("Rendimento mensal (R$)")
plt.xticks(rotation=35, ha="right")
fig.tight_layout()
fig.savefig("graficos/06_rendimento_por_escolaridade.png")
plt.close(fig)

with open("relatorio_estatisticas.md", "w", encoding="utf-8") as f:
    f.write("# Relatorio de estatisticas descritivas\n")
    f.write("Fonte: IBGE, PNAD Continua trimestral, via API SIDRA (tabelas 5436, 5437, 5438)\n")
    f.write("".join(relatorio))

print("Analise concluida. Graficos em graficos/, relatorio em relatorio_estatisticas.md")
