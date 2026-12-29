# Análise Salarial por Faixa Etária, Gênero e Região — Brasil

Projeto de portfólio de análise de dados: estatística descritiva, limpeza de
dados e visualização, usando como base padrões reais de rendimento do
trabalho publicados pelo IBGE (PNAD Contínua), segmentados por faixa etária,
gênero e região do Brasil.

## Sobre os dados

**Importante — leia antes de usar em uma proposta de cliente:** a base
`dados/rendimento_bruto.csv` é uma **amostra simulada de 30.000 "trabalhadores"**,
gerada estatisticamente (distribuição lognormal, calibrada por grupo). Ela **não
é** um extrato direto dos microdados do IBGE.

Isso aconteceu porque os microdados completos da PNAD Contínua só são
distribuídos pelo IBGE em arquivos próprios de largura fixa (vários GB por
trimestre, exigindo o leitor oficial do IBGE), e o ambiente usado para montar
este projeto não tinha acesso de rede ao site do IBGE para baixar esse pacote.

Para manter o projeto honesto e, ao mesmo tempo, realista, os parâmetros da
simulação (médias por gênero e por região, hierarquia entre regiões, curva de
rendimento por idade) foram **calibrados para reproduzir os números oficiais
publicados pelo IBGE**:

- Rendimento médio mensal nacional (todos os trabalhos), 2024: **R$ 3.057**
  — [IBGE Agência de Notícias](https://agenciadenoticias.ibge.gov.br/pt/agencia-noticias/43302-rendimento-per-capita-e-recorde-e-desigualdades-caem-ao-menor-nivel-desde-2012.html)
- Rendimento médio do trabalho principal, 4º tri/2023: homens **R$ 3.233**,
  mulheres **R$ 2.562** (mulheres ganham ~20,8% a menos)
  — [Agência Brasil](https://agenciabrasil.ebc.com.br/economia/noticia/2024-02/rendimento-de-mulheres-em-2023-e-20-menor-que-o-dos-homens)
- Hierarquia regional histórica da PNAD Contínua: Sudeste e Centro-Oeste acima
  da média nacional; Sul próximo da média; Nordeste e Norte abaixo — padrão
  amplamente documentado em todas as divulgações trimestrais do IBGE.

A curva de rendimento por idade (crescimento até os 45-59 anos, leve queda
depois) e o efeito da escolaridade seguem padrões típicos de pesquisas
domiciliares de renda no Brasil, mas não foram calibrados a uma fonte
numérica específica.

**Para um projeto real com um cliente**, o próximo passo é trocar a etapa de
geração (`scripts/01_gerar_dados.py`) pelos microdados oficiais da PNAD
Contínua (ou RAIS/CAGED, conforme o caso), usando o leitor oficial do IBGE
(pacote `PNADcIBGE` em R, ou `pyreadstat`/parsing de largura fixa em Python).
Todo o restante do pipeline (limpeza, análise, gráficos) funciona do mesmo
jeito, bastando apontar para o novo CSV.

## Estrutura do projeto

```
portfolio-analise-salarial/
├── README.md
├── relatorio_estatisticas.md       # saída da análise (tabelas)
├── dados/
│   ├── rendimento_bruto.csv        # base simulada (antes da limpeza)
│   └── rendimento_limpo.csv        # base após limpeza
├── graficos/                       # gráficos gerados pela análise (PNG)
└── scripts/
    ├── 01_gerar_dados.py           # geração da base simulada calibrada
    ├── 02_limpeza.py               # tratamento de nulos e outliers
    └── 03_analise.py               # estatísticas descritivas + gráficos
```

## Como rodar

```bash
pip install pandas numpy matplotlib seaborn
cd portfolio-analise-salarial
python scripts/01_gerar_dados.py   # gera dados/rendimento_bruto.csv
python scripts/02_limpeza.py       # gera dados/rendimento_limpo.csv
python scripts/03_analise.py       # gera graficos/ e relatorio_estatisticas.md
```

## Metodologia

1. **Geração/obtenção dos dados** — ver seção "Sobre os dados" acima.
2. **Limpeza**:
   - Linhas sem rendimento, idade, sexo ou região são descartadas.
   - Escolaridade ausente vira a categoria `"Não informado"` em vez de
     descartar a linha (evita perder sinal de renda/região/idade).
   - Outliers de rendimento são removidos **por região** usando a regra do
     IQR (intervalo interquartil, limite de 3×IQR), porque o patamar de
     renda varia muito entre regiões — um corte global penalizaria
     desproporcionalmente regiões mais ricas.
   - Idades fora da faixa 14–100 e rendimentos ≤ 0 são descartados.
   - No total, ~1,3% dos registros simulados foram removidos nesta etapa
     (incluindo outliers propositalmente injetados na geração dos dados,
     para que o pipeline de limpeza tivesse algo real para tratar).
3. **Análise**: estatísticas descritivas (média, mediana, desvio-padrão) por
   gênero, faixa etária, região e escolaridade, além de cruzamentos
   (gênero × região, gênero × idade).

## Principais achados (na amostra simulada)

- **Gap de gênero**: mulheres ganham, em média, **19,1% a menos** que homens
  (R$ 2.944,80 vs R$ 3.639,20) — consistente com o gap oficial de ~20,8%
  medido pelo IBGE no 4º tri/2023.
- **O gap de gênero existe em todas as regiões**, variando de 17,2% (Sul) a
  20,4% (Centro-Oeste) — ou seja, não é explicado apenas por diferenças
  regionais.
- **Região**: Sudeste (R$ 3.849) e Centro-Oeste (R$ 3.741) têm o maior
  rendimento médio; Nordeste (R$ 2.346) e Norte (R$ 2.520) têm o menor —
  reproduzindo a hierarquia regional historicamente observada na PNAD
  Contínua.
- **Idade**: o rendimento cresce da faixa 18-24 (R$ 1.933) até 45-59 anos
  (R$ 3.987), caindo levemente após os 60 anos (R$ 3.572) — padrão típico de
  ciclo de carreira.
- **Escolaridade**: quem tem pós-graduação ganha, em média, mais que o dobro
  de quem tem apenas o ensino fundamental (R$ 4.898 vs R$ 2.324).

Ver `relatorio_estatisticas.md` para as tabelas completas e `graficos/` para
as visualizações.

## Habilidades demonstradas

- Limpeza e tratamento de dados (valores ausentes, outliers por grupo)
- Estatística descritiva aplicada (média, mediana, desvio-padrão, gaps
  percentuais)
- Visualização de dados com `matplotlib`/`seaborn`
- Documentação transparente de metodologia e limitações dos dados —
  habilidade essencial em projetos de dados para clientes
