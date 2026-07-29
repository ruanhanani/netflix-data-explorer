"""
🎬 Netflix Data Explorer — Dashboard Interativo
Análise exploratória do catálogo Netflix com Streamlit + Plotly
"""

import os
import warnings
from datetime import datetime

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────
# Config da página
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Netflix Data Explorer",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS personalizado — tema Netflix
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Fundo geral */
    .stApp { background-color: #141414; color: #e5e5e5; }

    /* Sidebar */
    [data-testid="stSidebar"] { background-color: #1a1a1a; border-right: 1px solid #333; }
    [data-testid="stSidebar"] * { color: #e5e5e5 !important; }

    /* Cabeçalho */
    .netflix-header {
        text-align: center;
        padding: 2rem 0 1rem;
    }
    .netflix-logo {
        font-size: 3.5rem;
        font-weight: 900;
        color: #E50914;
        letter-spacing: -2px;
        text-shadow: 2px 2px 8px rgba(229,9,20,0.4);
    }
    .netflix-subtitle {
        font-size: 1.1rem;
        color: #aaa;
        margin-top: 0.3rem;
    }

    /* Cards de métrica */
    .metric-card {
        background: linear-gradient(135deg, #1f1f1f 0%, #2a2a2a 100%);
        border: 1px solid #333;
        border-radius: 12px;
        padding: 1.4rem 1rem;
        text-align: center;
        transition: transform 0.2s;
    }
    .metric-card:hover { transform: translateY(-3px); border-color: #E50914; }
    .metric-number { font-size: 2.2rem; font-weight: 700; color: #E50914; }
    .metric-label  { font-size: 0.85rem; color: #999; margin-top: 0.3rem; text-transform: uppercase; letter-spacing: 1px; }
    .metric-delta  { font-size: 0.8rem; color: #46d369; margin-top: 0.2rem; }

    /* Seções */
    .section-title {
        font-size: 1.4rem;
        font-weight: 700;
        color: #fff;
        border-left: 4px solid #E50914;
        padding-left: 0.8rem;
        margin: 2rem 0 1rem;
    }

    /* Botões */
    .stButton > button { background-color: #E50914; color: white; border: none; border-radius: 6px; }
    .stButton > button:hover { background-color: #b20710; }

    /* Selectbox e sliders */
    .stSelectbox > div > div, .stMultiSelect > div > div { background-color: #2a2a2a; border-color: #444; }

    /* Divisor */
    hr { border-color: #333; }

    /* Esconder rodapé Streamlit */
    footer { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Carregar / gerar dados
# ─────────────────────────────────────────────
@st.cache_data(show_spinner="Carregando catálogo Netflix...")
def load_data():
    csv_path = os.path.join("data", "netflix_titles.csv")
    if not os.path.exists(csv_path):
        # Gera dataset sintético caso o CSV não exista
        from generate_data import generate_dataset
        df = generate_dataset()
        df.to_csv(csv_path, index=False)
    else:
        df = pd.read_csv(csv_path)

    # ── Limpeza ──
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

    # Garantir coluna "type" normalizada
    if "type" in df.columns:
        df["type"] = df["type"].str.strip()

    # Data de adição
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce", dayfirst=False)
    df["year_added"]  = df["date_added"].dt.year
    df["month_added"] = df["date_added"].dt.month
    df["month_name"]  = df["date_added"].dt.strftime("%b")

    # Duração numérica
    df["duration_int"] = df["duration"].str.extract(r"(\d+)").astype(float)

    # Explode países (pode ser lista separada por vírgula)
    df["country_first"] = df["country"].str.split(",").str[0].str.strip()

    # Tradução de países para português
    COUNTRY_PT = {
        "United States": "Estados Unidos", "India": "Índia",
        "United Kingdom": "Reino Unido", "Canada": "Canadá",
        "France": "França", "Japan": "Japão",
        "South Korea": "Coreia do Sul", "Spain": "Espanha",
        "Mexico": "México", "Germany": "Alemanha",
        "Brazil": "Brasil", "Australia": "Austrália",
        "Italy": "Itália", "Turkey": "Turquia",
        "Nigeria": "Nigéria", "Argentina": "Argentina",
        "Philippines": "Filipinas", "Thailand": "Tailândia",
        "China": "China", "Egypt": "Egito",
        "Colombia": "Colômbia", "Indonesia": "Indonésia",
        "Sweden": "Suécia", "Denmark": "Dinamarca",
        "Belgium": "Bélgica", "Hong Kong": "Hong Kong",
        "Taiwan": "Taiwan", "New Zealand": "Nova Zelândia",
        "Israel": "Israel", "Poland": "Polônia",
        "Portugal": "Portugal", "South Africa": "África do Sul",
        "Pakistan": "Paquistão", "Bangladesh": "Bangladesh",
        "Netherlands": "Países Baixos", "Russia": "Rússia",
        "Singapore": "Singapura", "Malaysia": "Malásia",
        "Kenya": "Quênia", "Ghana": "Gana",
        "Chile": "Chile", "Peru": "Peru",
        "Venezuela": "Venezuela", "Ukraine": "Ucrânia",
        "Romania": "Romênia", "Czech Republic": "República Tcheca",
        "Hungary": "Hungria", "Greece": "Grécia",
        "Austria": "Áustria", "Switzerland": "Suíça",
        "Norway": "Noruega", "Finland": "Finlândia",
        "Ireland": "Irlanda", "Saudi Arabia": "Arábia Saudita",
        "UAE": "Emirados Árabes", "Lebanon": "Líbano",
        "Morocco": "Marrocos", "Ethiopia": "Etiópia",
        "Zimbabwe": "Zimbábue", "Senegal": "Senegal",
        "Jordan": "Jordânia", "Iran": "Irã",
        "Iraq": "Iraque", "Afghanistan": "Afeganistão",
        "Sri Lanka": "Sri Lanka", "Nepal": "Nepal",
        "Vietnam": "Vietnã", "Cambodia": "Camboja",
    }
    df["country_pt"] = df["country_first"].map(lambda c: COUNTRY_PT.get(c, c))

    # Explode gêneros
    df["genres_list"] = df["listed_in"].str.split(",").apply(
        # tupla é hashável (evita erro no cache do Streamlit)
        lambda x: tuple(g.strip() for g in x) if isinstance(x, list) else tuple()
    )

    # Classificação Indicativa brasileira
    RATING_BR = {
        "G"     : "Livre",
        "TV-G"  : "Livre",
        "TV-Y"  : "Livre",
        "TV-Y7" : "Livre",
        "PG"    : "10+",
        "TV-PG" : "10+",
        "PG-13" : "12+",
        "TV-14" : "14+",
        "R"     : "16+",
        "TV-MA" : "18+",
        "NC-17" : "18+",
        "NR"    : "Não Classificado",
        "UR"    : "Não Classificado",
    }
    df["rating_br"] = df["rating"].map(lambda r: RATING_BR.get(r, "Não Classificado"))

    return df


df_full = load_data()

# ─────────────────────────────────────────────
# Sidebar — Filtros
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ Filtros")
    st.markdown("---")

    content_filter_pt = st.multiselect(
        "Tipo de conteúdo",
        options=["Filme", "Série"],
        default=["Filme", "Série"],
    )
    content_filter = [("Movie" if c == "Filme" else "TV Show") for c in content_filter_pt]

    year_min, year_max = int(df_full["release_year"].min()), int(df_full["release_year"].max())
    year_range = st.slider(
        "Ano de lançamento",
        min_value=year_min,
        max_value=year_max,
        value=(2000, year_max),
    )

    BR_ORDER = ["Livre", "10+", "12+", "14+", "16+", "18+", "Não Classificado"]
    all_ratings_br = [r for r in BR_ORDER if r in df_full["rating_br"].unique()]
    rating_filter_br = st.multiselect(
        "Classificação etária",
        options=all_ratings_br,
        default=all_ratings_br,
    )
    rating_filter = df_full[df_full["rating_br"].isin(rating_filter_br)]["rating"].dropna().unique().tolist()

    top_countries_en = df_full["country_first"].value_counts().head(20).index.tolist()
    top_countries_pt = df_full[df_full["country_first"].isin(top_countries_en)][
        ["country_first", "country_pt"]
    ].drop_duplicates().set_index("country_first")["country_pt"].to_dict()
    top_countries_options = [top_countries_pt.get(c, c) for c in top_countries_en]

    country_filter_pt = st.multiselect(
        "País (top 20)",
        options=top_countries_options,
        default=top_countries_options,
    )
    pt_to_en = {v: k for k, v in top_countries_pt.items()}
    country_filter = [pt_to_en.get(c, c) for c in country_filter_pt]

    st.markdown("---")
    st.markdown(
        "<small style='color:#666'>Dados: catálogo Netflix simulado<br>"
        "com base em estatísticas públicas reais.</small>",
        unsafe_allow_html=True,
    )

# ─────────────────────────────────────────────
# Filtrar dataframe
# ─────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def filter_df(df, content_filter, year_range, rating_filter, country_filter):
    mask = (
        df["type"].isin(content_filter)
        & df["release_year"].between(*year_range)
        & df["rating"].isin(rating_filter)
        & df["country_first"].isin(country_filter)
    )
    return df[mask].copy()


df = filter_df(df_full, content_filter, year_range, rating_filter, country_filter)

# ─────────────────────────────────────────────
# Paleta de cores Netflix
# ─────────────────────────────────────────────
RED     = "#E50914"
DARK    = "#141414"
GRAY    = "#2a2a2a"
LIGHT   = "#e5e5e5"
GREEN   = "#46d369"
ORANGE  = "#f5a623"
COLORS  = [RED, "#831010", "#ff4c4c", ORANGE, "#f5d623",
           GREEN, "#17a2b8", "#6f42c1", "#e83e8c", "#fd7e14"]

PLOTLY_LAYOUT = dict(
    paper_bgcolor=DARK,
    plot_bgcolor="#1a1a1a",
    font=dict(color=LIGHT, family="Arial"),
    legend=dict(bgcolor="#1f1f1f", bordercolor="#333", borderwidth=1),
    margin=dict(t=40, b=40, l=40, r=20),
)


# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
st.markdown("""
<div class="netflix-header">
    <div class="netflix-logo">NETFLIX</div>
    <div class="netflix-subtitle">🎬 Data Explorer — Análise Exploratória do Catálogo</div>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# ─────────────────────────────────────────────
# KPIs
# ─────────────────────────────────────────────
n_total   = len(df)
n_movies  = len(df[df["type"] == "Movie"])
n_shows   = len(df[df["type"] == "TV Show"])
n_countries = df["country_first"].nunique()
avg_dur_movie = df[df["type"] == "Movie"]["duration_int"].mean()
pct_movie = n_movies / n_total * 100 if n_total else 0

col1, col2, col3, col4, col5, col6 = st.columns(6)

kpis = [
    (col1, str(f"{n_total:,}").replace(",", "."), "Títulos", f"{pct_movie:.0f}% filmes"),
    (col2, f"{n_movies:,}".replace(",", "."), "Filmes", "🎬"),
    (col3, f"{n_shows:,}".replace(",", "."), "Séries", "📺"),
    (col4, str(n_countries), "Países", "🌍"),
    (col5, f"{avg_dur_movie:.0f} min", "Duração Média", "Filmes"),
    (col6, str(year_range[1] - year_range[0]), "Anos analisados", f"{year_range[0]}–{year_range[1]}"),
]

for col, number, label, delta in kpis:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-number">{number}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-delta">{delta}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Linha 1: Distribuição + Evolução temporal
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">📊 Visão Geral do Catálogo</div>', unsafe_allow_html=True)

col_a, col_b = st.columns([1, 2])

with col_a:
    # Donut — Filmes vs Séries
    type_counts = df["type"].value_counts()
    labels_pt = [("Filme" if l == "Movie" else "Série") for l in type_counts.index]
    fig_donut = go.Figure(go.Pie(
        labels=labels_pt,
        values=type_counts.values,
        hole=0.6,
        marker_colors=[RED, GREEN],
        textfont_size=13,
        textinfo="label+percent",
    ))
    fig_donut.update_layout(
        title="Filmes vs Séries",
        **PLOTLY_LAYOUT,
        showlegend=False,
        annotations=[dict(
            text=f"<b>{n_total:,}</b><br>títulos".replace(",", "."),
            x=0.5, y=0.5,
            font=dict(size=16, color=LIGHT),
            showarrow=False,
        )],
    )
    st.plotly_chart(fig_donut, use_container_width=True)

with col_b:
    # Área — Conteúdo adicionado por ano
    yearly = (
        df.dropna(subset=["year_added"])
        .groupby(["year_added", "type"])
        .size()
        .reset_index(name="count")
    )
    yearly = yearly[yearly["year_added"] >= 2008]

    yearly["type_pt"] = yearly["type"].map({"Movie": "Filme", "TV Show": "Série"})
    fig_area = px.area(
        yearly,
        x="year_added",
        y="count",
        color="type_pt",
        color_discrete_map={"Filme": RED, "Série": GREEN},
        labels={"year_added": "Ano", "count": "Títulos adicionados", "type_pt": "Tipo"},
        title="Conteúdo Adicionado ao Catálogo por Ano",
    )
    fig_area.update_traces(line_width=2)
    fig_area.update_layout(**PLOTLY_LAYOUT)
    st.plotly_chart(fig_area, use_container_width=True)

# ─────────────────────────────────────────────
# Linha 2: Mapa + Classificação etária
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🌍 Distribuição Geográfica e Público-Alvo</div>', unsafe_allow_html=True)

col_c, col_d = st.columns([2, 1])

with col_c:
    country_pt_map = df[["country_first", "country_pt"]].drop_duplicates()
    country_counts = (
        df["country_first"]
        .value_counts()
        .reset_index()
    )
    country_counts.columns = ["country", "count"]
    country_counts = country_counts.merge(country_pt_map, left_on="country", right_on="country_first", how="left")

    fig_map = px.choropleth(
        country_counts,
        locations="country",
        locationmode="country names",
        color="count",
        hover_name="country_pt",
        hover_data={"count": True, "country": False, "country_first": False},
        color_continuous_scale=[[0, "#1a1a1a"], [0.3, "#831010"], [1.0, RED]],
        title="Títulos por País de Origem",
        labels={"count": "Títulos", "country_pt": "País"},
    )
    fig_map.update_layout(
        **PLOTLY_LAYOUT,
        geo=dict(
            bgcolor=DARK,
            showframe=False,
            showcoastlines=True,
            coastlinecolor="#333",
            showland=True,
            landcolor="#1f1f1f",
            showocean=True,
            oceancolor=DARK,
            showcountries=True,
            countrycolor="#333",
        ),
        coloraxis_colorbar=dict(
            title=dict(text="Títulos", font=dict(color=LIGHT)),
            tickfont=dict(color=LIGHT),
        ),
    )
    st.plotly_chart(fig_map, use_container_width=True)

with col_d:
    BR_ORDER = ["Livre", "10+", "12+", "14+", "16+", "18+", "Não Classificado"]
    BR_COLORS = {
        "Livre"            : "#46d369",
        "10+"              : "#a8d86e",
        "12+"              : "#f5d623",
        "14+"              : "#f5a623",
        "16+"              : "#ff6b35",
        "18+"              : "#E50914",
        "Não Classificado" : "#666666",
    }

    rating_br_counts = (
        df.groupby("rating_br")
        .size()
        .reset_index(name="count")
    )
    rating_br_counts["order"] = rating_br_counts["rating_br"].map(
        {r: i for i, r in enumerate(BR_ORDER)}
    )
    rating_br_counts = rating_br_counts.sort_values("order")

    fig_rating = px.bar(
        rating_br_counts,
        x="count",
        y="rating_br",
        orientation="h",
        color="rating_br",
        color_discrete_map=BR_COLORS,
        title="Classificação Etária",
        labels={"count": "Títulos", "rating_br": "Faixa Etária"},
        text="count",
        category_orders={"rating_br": BR_ORDER},
    )
    fig_rating.update_traces(
        textposition="inside",
        textfont=dict(color="white", size=13, family="Arial Black"),
        marker_line_width=0,
        insidetextanchor="end",
    )
    fig_rating.update_layout(
        **PLOTLY_LAYOUT,
        showlegend=False,
        xaxis=dict(showticklabels=False, showgrid=False, range=[0, rating_br_counts["count"].max() * 1.05]),
        yaxis=dict(showgrid=False, title=""),
    )
    fig_rating.update_layout(margin=dict(t=40, b=20, l=10, r=20))
    st.plotly_chart(fig_rating, use_container_width=True)

# ─────────────────────────────────────────────
# Linha 3: Top gêneros + Duração
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🎭 Gêneros e Duração</div>', unsafe_allow_html=True)

col_e, col_f = st.columns(2)

with col_e:
    # Treemap dos gêneros
    all_genres = df["genres_list"].explode()
    genre_counts = all_genres.value_counts().head(20).reset_index()
    genre_counts.columns = ["genre", "count"]

    fig_treemap = px.treemap(
        genre_counts,
        path=["genre"],
        values="count",
        color="count",
        color_continuous_scale=[[0, "#2a0a0a"], [0.5, "#831010"], [1, RED]],
        title="Top 20 Gêneros (área proporcional à quantidade)",
    )
    fig_treemap.update_traces(
        textfont=dict(size=13, color="white"),
        marker_line_width=2,
        marker_line_color=DARK,
    )
    fig_treemap.update_layout(**PLOTLY_LAYOUT, coloraxis_showscale=False)
    st.plotly_chart(fig_treemap, use_container_width=True)

with col_f:
    # Histograma de duração dos filmes
    movies_df = df[(df["type"] == "Movie") & (df["duration_int"].notna())]
    shows_df  = df[(df["type"] == "TV Show") & (df["duration_int"].notna())]

    fig_dur = make_subplots(
        rows=2, cols=1,
        subplot_titles=["Duração dos Filmes (minutos)", "Número de Temporadas (Séries)"],
        vertical_spacing=0.18,
    )

    fig_dur.add_trace(
        go.Histogram(
            x=movies_df["duration_int"],
            nbinsx=40,
            marker_color=RED,
            opacity=0.85,
            name="Filmes",
        ),
        row=1, col=1,
    )

    seasons_count = shows_df["duration_int"].value_counts().sort_index().reset_index()
    seasons_count.columns = ["seasons", "count"]
    fig_dur.add_trace(
        go.Bar(
            x=seasons_count["seasons"].astype(int).astype(str),
            y=seasons_count["count"],
            marker_color=GREEN,
            opacity=0.85,
            name="Séries",
        ),
        row=2, col=1,
    )

    fig_dur.update_layout(
        **PLOTLY_LAYOUT,
        title_text="Distribuição de Duração",
        showlegend=False,
        height=480,
    )
    fig_dur.update_xaxes(showgrid=False)
    fig_dur.update_yaxes(gridcolor="#2a2a2a")
    st.plotly_chart(fig_dur, use_container_width=True)

# ─────────────────────────────────────────────
# Linha 4: Heatmap de lançamentos + Top países barra
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">📅 Sazonalidade e Top Países</div>', unsafe_allow_html=True)

col_g, col_h = st.columns([2, 1])

with col_g:
    # Heatmap — mês vs ano adicionado
    heatmap_df = (
        df.dropna(subset=["year_added", "month_added"])
        .groupby(["year_added", "month_added"])
        .size()
        .reset_index(name="count")
    )
    heatmap_df = heatmap_df[heatmap_df["year_added"] >= 2015]
    pivot = heatmap_df.pivot(index="month_added", columns="year_added", values="count").fillna(0)

    month_labels = ["Jan","Fev","Mar","Abr","Mai","Jun","Jul","Ago","Set","Out","Nov","Dez"]
    fig_heat = go.Figure(go.Heatmap(
        z=pivot.values,
        x=[str(int(c)) for c in pivot.columns],
        y=[month_labels[i-1] for i in pivot.index],
        colorscale=[[0, "#1a1a1a"], [0.3, "#831010"], [1.0, RED]],
        showscale=True,
        colorbar=dict(
            title=dict(text="Títulos", font=dict(color=LIGHT)),
            tickfont=dict(color=LIGHT),
        ),
    ))
    fig_heat.update_layout(
        title="Calor de Lançamentos por Mês e Ano",
        **PLOTLY_LAYOUT,
        xaxis=dict(title="Ano"),
        yaxis=dict(title="Mês", autorange="reversed"),
    )
    st.plotly_chart(fig_heat, use_container_width=True)

with col_h:
    top_n = st.slider("Top N países", 5, 20, 10, key="top_countries_slider")
    top_c = (
        df["country_first"]
        .value_counts()
        .head(top_n)
        .reset_index()
    )
    top_c.columns = ["country", "count"]
    top_c = top_c.merge(
        df[["country_first", "country_pt"]].drop_duplicates(),
        left_on="country", right_on="country_first", how="left"
    )
    top_c = top_c.sort_values("count")

    fig_country = px.bar(
        top_c,
        x="count",
        y="country_pt",
        orientation="h",
        color="count",
        color_continuous_scale=[[0, "#831010"], [1, RED]],
        title=f"Top {top_n} Países",
        labels={"count": "Títulos", "country_pt": "País"},
        text="count",
    )
    fig_country.update_traces(textposition="outside", textfont=dict(color=LIGHT))
    fig_country.update_layout(**PLOTLY_LAYOUT, showlegend=False, coloraxis_showscale=False)
    st.plotly_chart(fig_country, use_container_width=True)

# ─────────────────────────────────────────────
# Linha 5: Evolução do ano de lançamento
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">📈 Evolução dos Lançamentos ao Longo dos Anos</div>', unsafe_allow_html=True)

release_yearly = (
    df.groupby(["release_year", "type"])
    .size()
    .reset_index(name="count")
)
release_yearly = release_yearly[release_yearly["release_year"] >= 1990]
release_yearly["type_pt"] = release_yearly["type"].map({"Movie": "Filme", "TV Show": "Série"})

fig_release = px.line(
    release_yearly,
    x="release_year",
    y="count",
    color="type_pt",
    color_discrete_map={"Filme": RED, "Série": GREEN},
    labels={"release_year": "Ano de Lançamento", "count": "Nº de Títulos", "type_pt": "Tipo"},
    title="Volume de Títulos Lançados por Ano",
    markers=True,
)
fig_release.update_traces(line_width=2.5, marker_size=4)
fig_release.update_layout(**PLOTLY_LAYOUT, height=350)
fig_release.update_xaxes(showgrid=False)
fig_release.update_yaxes(gridcolor="#2a2a2a")
st.plotly_chart(fig_release, use_container_width=True)

# ─────────────────────────────────────────────
# Linha 6: Tabela exploratória
# ─────────────────────────────────────────────
st.markdown('<div class="section-title">🔍 Explorar Títulos</div>', unsafe_allow_html=True)

search = st.text_input("🔎 Buscar título ou gênero", placeholder="ex: Drama, Comedy, Action...")

show_cols = ["title", "type", "release_year", "rating_br", "duration", "listed_in", "country_pt"]
df_table = df[show_cols].copy()
df_table.columns = ["Título", "Tipo", "Ano", "Classificação", "Duração", "Gêneros", "País"]
df_table["Tipo"] = df_table["Tipo"].map({"Movie": "Filme", "TV Show": "Série"})

if search:
    mask = (
        df_table["Título"].str.contains(search, case=False, na=False)
        | df_table["Gêneros"].str.contains(search, case=False, na=False)
    )
    df_table = df_table[mask]

st.dataframe(
    df_table.head(100),
    use_container_width=True,
    height=350,
)
st.caption(f"Exibindo {min(100, len(df_table))} de {len(df_table)} títulos filtrados.")

# ─────────────────────────────────────────────
# Rodapé
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#555; font-size:0.8rem;'>"
    "Netflix Data Explorer · Projeto de Data Science · "
    f"Gerado em {datetime.now().strftime('%d/%m/%Y')}"
    "</div>",
    unsafe_allow_html=True,
)
