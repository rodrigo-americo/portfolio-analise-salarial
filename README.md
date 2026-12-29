# Análise Salarial por Faixa Etária, Gênero, Região e Escolaridade — Brasil

Projeto de portfólio de análise de dados: coleta via API, limpeza de dados e
visualização, usando **dados oficiais e reais** de rendimento do trabalho
publicados pelo IBGE (PNAD Contínua), segmentados por gênero, faixa etária,
região e nível de instrução.

## Sobre os dados

Os dados vêm **diretamente da API pública do IBGE (SIDRA)**, que publica as
séries já calculadas da PNAD Contínua trimestral a cada novo trimestre
divulgado — não são simulados nem estimados.

Tabelas usadas (variável: rendimento médio mensal real, habitualmente
recebido em todos os trabalhos, pessoas de 14 anos ou mais ocupadas):

- [Tabela 5436](https://sidra.ibge.gov.br/tabela/5436) — por sexo
- [Tabela 5437](https://sidra.ibge.gov.br/tabela/5437) — por grupo de idade
- [Tabela 5438](https://sidra.ibge.gov.br/tabela/5438) — por nível de instrução

Todas as consultas cobrem Brasil e as 5 Grandes Regiões, no trimestre mais
recente disponível (a série por gênero também é baixada para os últimos 8
trimestres, para mostrar a evolução no tempo).

**Por que a API agregada do SIDRA, e não os microdados brutos da PNAD
Contínua?** O IBGE também distribui os microdados individuais completos
(arquivos próprios de largura fixa, ~200 MB por trimestre, com centenas de
variáveis, que exigem o dicionário oficial para decodificar cada coluna). Para
esta análise, as séries agregadas que o próprio IBGE já apura e publica via
API são a fonte mais robusta e verificável: são os números oficiais, sem
risco de erro na leitura manual do layout de colunas de um arquivo de
microdados. A limitação dessa escolha é que a base não tem um registro por
pessoa — por isso os gráficos abaixo comparam médias entre grupos (gênero,
idade, região, escolaridade) e sua evolução no tempo, em vez de uma
distribuição individual de salários.

## Estrutura do projeto

```
portfolio-analise-salarial/
├── README.md
├── relatorio_estatisticas.md         # saída da análise (tabelas)
├── dados/
│   ├── rendimento_atual_bruto.csv    # resposta bruta da API (trimestre atual)
│   ├── tendencia_sexo_bruto.csv      # resposta bruta da API (série temporal)
│   ├── rendimento_limpo.csv          # base tratada (trimestre atual)
│   └── tendencia_sexo_limpa.csv      # base tratada (série temporal)
├── graficos/                         # gráficos gerados pela análise (PNG)
└── scripts/
    ├── 01_baixar_dados.py            # baixa os dados reais da API do IBGE
    ├── 02_limpeza.py                 # tratamento de valores ausentes/sigilosos
    └── 03_analise.py                 # estatísticas descritivas + gráficos
```

## Como rodar

```bash
pip install pandas numpy matplotlib seaborn
cd portfolio-analise-salarial
python scripts/01_baixar_dados.py   # baixa dados/*_bruto.csv da API do IBGE
python scripts/02_limpeza.py        # gera dados/rendimento_limpo.csv e tendencia_sexo_limpa.csv
python scripts/03_analise.py        # gera graficos/ e relatorio_estatisticas.md
```

## Metodologia

1. **Coleta**: requisições HTTP à API SIDRA do IBGE (`apisidra.ibge.gov.br`),
   pedindo o rendimento médio por sexo, grupo de idade e nível de instrução,
   para Brasil e Grandes Regiões.
2. **Limpeza**:
   - Células sem valor (a API do IBGE retorna `"..."` para "não se aplica" e
     `"-"` para dado sigiloso/inexistente) são descartadas.
   - A categoria agregada `"Total"` de cada dimensão é removida, pois já é
     coberta pela análise geral por região — mantê-la duplicaria informação
     nos gráficos de "rendimento por categoria".
   - Regiões e categorias (faixa etária, escolaridade) são ordenadas de forma
     estável para os gráficos.
3. **Análise**: estatísticas descritivas por gênero, faixa etária, região e
   escolaridade, cruzamento gênero × região (gap salarial por região) e
   evolução temporal do rendimento por gênero nos últimos 8 trimestres.

## Principais achados (3º trimestre de 2026, dados oficiais do IBGE)

![Rendimento médio por gênero](graficos/01_rendimento_por_genero.png)

- **Gap de gênero**: mulheres ganham, em média, **20,6% a menos** que homens
  no Brasil (R$ 3.302 vs R$ 4.160).

![Rendimento médio por gênero e região](graficos/04_genero_por_regiao.png)

- **O gap de gênero existe em todas as regiões**, mas varia bastante: de
  11,3% no Nordeste a 24,5% no Sudeste — ou seja, a desigualdade regional e a
  de gênero não se sobrepõem de forma simples.

![Rendimento médio por região](graficos/03_rendimento_por_regiao.png)

- **Região**: Centro-Oeste (R$ 4.320) e Sul (R$ 4.239) têm o maior
  rendimento médio; Norte (R$ 2.860) e Nordeste (R$ 2.687) têm o menor.

![Rendimento médio por faixa etária](graficos/02_rendimento_por_idade.png)

- **Idade**: o rendimento cresce de forma acentuada até os 40-59 anos
  (R$ 4.341), com leve queda na faixa de 60 anos ou mais (R$ 4.202) — padrão
  típico de ciclo de carreira.

![Evolução do rendimento por gênero](graficos/05_evolucao_genero.png)

- **Evolução temporal**: nos últimos 8 trimestres, o rendimento médio real
  cresceu tanto para homens (de R$ 3.930 para R$ 4.160) quanto para mulheres
  (de R$ 3.095 para R$ 3.302), mas o gap em reais entre os dois grupos
  praticamente não diminuiu.

![Rendimento médio por escolaridade](graficos/06_rendimento_por_escolaridade.png)

- **Escolaridade**: quem tem ensino superior completo ganha, em média,
  **mais de quatro vezes** o rendimento de quem não concluiu o ensino
  fundamental (R$ 7.342 vs R$ 1.724).

Ver `relatorio_estatisticas.md` para as tabelas completas e `graficos/` para
todas as visualizações.

## Habilidades demonstradas

- Coleta de dados reais via API pública (requests HTTP, paginação por
  parâmetros, tratamento de erros de rede)
- Limpeza e tratamento de dados (valores ausentes/sigilosos, categorias
  redundantes)
- Estatística descritiva aplicada (médias, gaps percentuais, séries
  temporais)
- Visualização de dados com `matplotlib`/`seaborn`
- Documentação transparente de fonte e metodologia dos dados — habilidade
  essencial em projetos de dados para clientes
