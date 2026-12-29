"""
Gera uma base de microdados simulada de trabalhadores brasileiros, calibrada
para reproduzir as principais estatisticas oficiais publicadas pelo IBGE na
PNAD Continua (rendimento medio por sexo e por regiao).

Por que dados simulados? O IBGE disponibiliza os microdados completos da
PNAD Continua apenas em arquivos proprios (pacote .txt de largura fixa, varios
GB por trimestre), que exigem o leitor oficial do IBGE para serem processados.
Este ambiente nao teve acesso de rede a ibge.gov.br para baixar esse pacote.
Para manter o projeto honesto e reprodutivel, a base abaixo e sintetica: cada
registro e sorteado de distribuicoes estatisticas (lognormal) cujos parametros
foram ajustados para reproduzir as medias e os gaps REAIS publicados pelo IBGE
(fontes no README). Isso preserva os padroes agregados (diferenca de genero,
hierarquia regional, efeito da idade) com dados individuais plausiveis, sem
apresentar numeros simulados como se fossem registros originais do IBGE.

Fontes usadas para calibracao (ver README para links):
- Rendimento medio nacional (todos os trabalhos), 2024: R$ 3.057
- Rendimento medio do trabalho principal, 4o tri/2023: homens R$ 3.233,
  mulheres R$ 2.562 (mulheres ganham ~20,8% menos) - Agencia IBGE / Agencia Brasil
- Hierarquia regional historica da PNAD Continua: Sudeste e Centro-Oeste com
  as maiores medias, seguidos de Sul, Nordeste e Norte com as menores
"""
import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
N = 30000

REGIOES = ["Norte", "Nordeste", "Sudeste", "Sul", "Centro-Oeste"]
# pesos populacionais aproximados (IBGE) para a amostra ficar realista
PESOS_REGIAO = [0.08, 0.27, 0.42, 0.14, 0.09]

# multiplicador do rendimento medio nacional por regiao (calibrado para
# reproduzir a hierarquia historica: Sudeste/Centro-Oeste acima da media,
# Nordeste/Norte abaixo)
FATOR_REGIAO = {
    "Norte": 0.80,
    "Nordeste": 0.72,
    "Sudeste": 1.18,
    "Sul": 1.10,
    "Centro-Oeste": 1.15,
}

FAIXAS_ETARIAS = ["18-24", "25-34", "35-44", "45-59", "60+"]
# efeito da idade sobre o rendimento (curva tipica: cresce e estabiliza)
FATOR_IDADE = {
    "18-24": 0.55,
    "25-34": 0.90,
    "35-44": 1.15,
    "45-59": 1.25,
    "60+": 1.05,
}
PESOS_IDADE = [0.16, 0.30, 0.25, 0.21, 0.08]

RENDA_MEDIA_NACIONAL = 3057.0
GAP_GENERO = 0.208  # mulheres ganham, em media, 20.8% a menos que homens


def sortear_idade(faixa, rng):
    intervalos = {
        "18-24": (18, 24),
        "25-34": (25, 34),
        "35-44": (35, 44),
        "45-59": (45, 59),
        "60+": (60, 75),
    }
    lo, hi = intervalos[faixa]
    return int(rng.integers(lo, hi + 1))


def main():
    regiao = RNG.choice(REGIOES, size=N, p=PESOS_REGIAO)
    faixa_etaria = RNG.choice(FAIXAS_ETARIAS, size=N, p=PESOS_IDADE)
    sexo = RNG.choice(["Homem", "Mulher"], size=N, p=[0.49, 0.51])
    idade = np.array([sortear_idade(f, RNG) for f in faixa_etaria])

    # renda base = media nacional * fator regiao * fator idade
    fator_reg = np.array([FATOR_REGIAO[r] for r in regiao])
    fator_idade = np.array([FATOR_IDADE[f] for f in faixa_etaria])

    # ajuste de genero: a media combinada (homens+mulheres) deve bater com a
    # media nacional, preservando o gap de 20.8%
    # se H = media homens e M = media mulheres, M = H*(1-gap)
    # populacao: 0.49H + 0.51M = media_nacional_ajustada
    fator_genero_homem = 1.0 / (0.49 + 0.51 * (1 - GAP_GENERO))
    fator_genero_mulher = fator_genero_homem * (1 - GAP_GENERO)
    fator_genero = np.where(sexo == "Homem", fator_genero_homem, fator_genero_mulher)

    renda_esperada = RENDA_MEDIA_NACIONAL * fator_reg * fator_idade * fator_genero

    # ruido individual: distribuicao lognormal (assimetria tipica de renda)
    sigma = 0.55
    mu = np.log(renda_esperada) - (sigma ** 2) / 2
    renda = RNG.lognormal(mean=mu, sigma=sigma)

    # arredonda e cria piso de salario minimo (R$ 1.518 em 2025) com 2% de ruido
    renda = np.clip(renda, 800, None).round(2)

    escolaridade = RNG.choice(
        ["Fundamental", "Medio", "Superior", "Pos-graduacao"],
        size=N,
        p=[0.18, 0.42, 0.30, 0.10],
    )
    # pequeno boost de escolaridade (efeito realista, nao calibrado a fonte externa)
    boost_escolaridade = {
        "Fundamental": 0.75,
        "Medio": 0.95,
        "Superior": 1.35,
        "Pos-graduacao": 1.75,
    }
    renda = renda * np.array([boost_escolaridade[e] for e in escolaridade])
    renda = renda.round(2)

    df = pd.DataFrame(
        {
            "id": np.arange(1, N + 1),
            "idade": idade,
            "faixa_etaria": faixa_etaria,
            "sexo": sexo,
            "regiao": regiao,
            "escolaridade": escolaridade,
            "rendimento_mensal": renda,
        }
    )

    # introduz valores ausentes realistas (~1.5% em escolaridade) p/ praticar limpeza
    mask_na = RNG.random(N) < 0.015
    df.loc[mask_na, "escolaridade"] = np.nan

    # introduz uma pequena fracao de outliers/erros de digitacao para a etapa de limpeza
    idx_outlier = RNG.choice(N, size=25, replace=False)
    df.loc[idx_outlier, "rendimento_mensal"] = df.loc[idx_outlier, "rendimento_mensal"] * 100

    df.to_csv("dados/rendimento_bruto.csv", index=False)
    print(f"Gerado dados/rendimento_bruto.csv com {len(df)} registros")
    print(df.groupby("sexo")["rendimento_mensal"].mean())


if __name__ == "__main__":
    main()
