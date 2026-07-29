# 🎬 Netflix Data Explorer

Dashboard interativo de **análise exploratória (EDA)** do catálogo Netflix — construído com Python, Streamlit e Plotly.

> Projeto de portfólio focado em **ciência de dados**, **análise exploratória** e **visualização interativa**.

---

## ✨ Destaques

- Dashboard dark theme inspirado na marca Netflix
- **8.800+ títulos** com filtros dinâmicos (tipo, ano, classificação, país)
- Classificação indicativa brasileira (Livre → 18+)
- Visualizações: donut, área empilhada, mapa coroplético, treemap, heatmap, histogramas
- Pipeline completo: geração/limpeza → feature engineering → filtros → visualização

---

## 📊 Análises incluídas

| Análise | Visualização |
|---|---|
| Filmes vs Séries | Donut chart |
| Crescimento do catálogo | Área empilhada |
| Origem geográfica | Mapa coroplético |
| Classificação etária (BR) | Barras coloridas |
| Top gêneros | Treemap |
| Duração / temporadas | Histograma + barras |
| Sazonalidade | Heatmap mês × ano |
| Top países | Barras horizontais |
| Busca de títulos | Tabela interativa |

---

## 🛠️ Stack

- **Python 3.10+**
- **Streamlit** — interface web reativa
- **Plotly** — gráficos interativos
- **Pandas / NumPy** — manipulação e feature engineering

---

## 🚀 Como rodar

```bash
git clone https://github.com/ruanhanani/netflix-data-explorer.git
cd netflix-data-explorer
pip install -r requirements.txt
python -m streamlit run app.py
```

Abra: [http://localhost:8501](http://localhost:8501)

---

## 🗂️ Estrutura

```
netflix-data-explorer/
├── app.py              # Dashboard Streamlit
├── generate_data.py    # Gerador de dados sintéticos realistas
├── requirements.txt
├── data/
│   └── netflix_titles.csv
└── README.md
```

---

## 🔬 Conceitos de Data Science aplicados

- **EDA (Exploratory Data Analysis)**
- **Data Cleaning** e normalização
- **Feature Engineering** (`year_added`, `duration_int`, `rating_br`, `country_pt`)
- **Análise temporal** e sazonalidade
- **Dados sintéticos** com distribuições calibradas
- **Caching de pipeline** (`@st.cache_data`)
- **Reproducibilidade** (`random_state=42`)

---

## 📌 Insights

- ~69% do catálogo é composto por filmes
- EUA lidera a produção (~30% dos títulos)
- Pico de adição de conteúdo entre 2018–2020
- 18+ é a faixa etária mais comum no catálogo filtrado
- Maioria das séries possui apenas 1 temporada

---

<p align="center">
  Feito por <a href="https://github.com/ruanhanani">Ruan Hanani</a> · Ciência / Análise / Engenharia de Dados
</p>
