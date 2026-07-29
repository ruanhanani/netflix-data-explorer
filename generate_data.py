"""
Gerador de dados sintéticos do catálogo Netflix.
Baseado em estatísticas públicas reais da plataforma (2008–2023).
Gera ~8.800 títulos com distribuições realistas.
"""

import numpy as np
import pandas as pd

np.random.seed(42)

# ─────────────────────────────────────────────
# Parâmetros baseados em dados reais públicos
# ─────────────────────────────────────────────

MOVIES_N = 6130
SHOWS_N  = 2690

GENRES_MOVIE = [
    "Dramas", "Comedies", "Documentaries", "Action & Adventure",
    "Thrillers", "Horror Movies", "Romantic Movies", "International Movies",
    "Children & Family Movies", "Stand-Up Comedy", "Cult Movies",
    "Music & Musicals", "Sports Movies", "Classic Movies", "Anime Features",
    "Faith & Spirituality", "LGBTQ Movies", "Independent Movies",
]
GENRES_MOVIE_WEIGHTS = [0.18, 0.14, 0.12, 0.10, 0.09, 0.07, 0.07,
                        0.06, 0.04, 0.03, 0.02, 0.02, 0.02, 0.01,
                        0.01, 0.005, 0.005, 0.025]

GENRES_SHOW = [
    "TV Dramas", "International TV Shows", "TV Comedies", "Crime TV Shows",
    "Docuseries", "Kids' TV", "Reality TV", "Anime Series",
    "TV Action & Adventure", "TV Thrillers", "Romantic TV Shows",
    "TV Mysteries", "Science & Nature TV", "Talk Shows",
    "TV Horror", "Classic & Cult TV", "Korean TV Shows",
    "British TV Shows", "Spanish-Language TV Shows",
]
GENRES_SHOW_WEIGHTS = [0.16, 0.13, 0.10, 0.09, 0.08, 0.07, 0.07,
                       0.06, 0.05, 0.04, 0.04, 0.03, 0.03, 0.02,
                       0.01, 0.01, 0.03, 0.02, 0.02]

RATINGS = {
    "Movie": (["TV-MA","R","PG-13","TV-14","PG","TV-PG","G","TV-G","NR","TV-Y","TV-Y7","NC-17"],
              [0.29,0.18,0.15,0.12,0.08,0.06,0.03,0.02,0.03,0.01,0.02,0.01]),
    "TV Show": (["TV-MA","TV-14","TV-PG","TV-Y7","TV-G","TV-Y","PG","NR"],
                [0.35,0.28,0.14,0.10,0.06,0.04,0.02,0.01]),
}

COUNTRIES = [
    "United States","India","United Kingdom","Canada","France","Japan",
    "South Korea","Spain","Mexico","Germany","Brazil","Australia",
    "Italy","Turkey","Nigeria","Argentina","Philippines","Thailand",
    "China","Egypt","Colombia","Indonesia","Sweden","Denmark","Belgium",
    "Hong Kong","Taiwan","New Zealand","Israel","Poland","Portugal",
    "South Africa","Pakistan","Bangladesh","Netherlands","Russia",
]
COUNTRY_WEIGHTS_MOVIE = [0.30,0.12,0.07,0.04,0.05,0.04,0.03,0.03,0.03,
                         0.03,0.03,0.02,0.02,0.02,0.02,0.01,0.01,0.01,
                         0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,0.01,
                         0.005,0.005,0.005,0.005,0.005,0.003,0.003,0.004,0.005]
COUNTRY_WEIGHTS_SHOW  = [0.28,0.08,0.09,0.04,0.04,0.06,0.07,0.04,0.03,
                         0.03,0.02,0.02,0.02,0.03,0.02,0.01,0.01,0.01,
                         0.02,0.01,0.01,0.01,0.01,0.01,0.005,0.01,0.01,
                         0.005,0.005,0.005,0.005,0.005,0.003,0.003,0.004,0.006]

DIRECTORS = [
    "Rajiv Chilaka","Jan Suter","Raúl Campos","Marcus Raboy","Jay Karas",
    "Martin Scorsese","Steven Spielberg","Alfonso Cuarón","Bong Joon-ho",
    "Park Chan-wook","Wong Kar-wai","Hayao Miyazaki","Quentin Tarantino",
    "Christopher Nolan","David Fincher","Rian Johnson","Denis Villeneuve",
    "Jordan Peele","Greta Gerwig","Barry Jenkins","Chloe Zhao",
    "Sofia Coppola","Wes Anderson","Paul Thomas Anderson","Spike Lee",
] + [f"Director_{i}" for i in range(200)]

ADJECTIVES = ["Dark","Lost","Last","First","Hidden","Broken","Sacred",
              "Wild","Silent","Forgotten","Rising","Falling","Secret",
              "Strange","Perfect","Beautiful","Dangerous","Endless","True","Real"]
NOUNS = ["Night","Blood","Love","Hope","World","Dream","Fire","Shadow",
         "Heart","Mind","Soul","Truth","Game","War","Life","Death",
         "Storm","Light","Road","House","City","Forest","Ocean","Mountain"]
PREPS = ["of the","in the","on the","beyond the","under the","above the"]


def random_title(rng):
    style = int(rng.integers(0, 3))
    if style == 0:
        return f"The {rng.choice(ADJECTIVES)} {rng.choice(NOUNS)}"
    elif style == 1:
        return f"{rng.choice(NOUNS)} {rng.choice(PREPS)} {rng.choice(NOUNS)}"
    else:
        return f"{rng.choice(ADJECTIVES)} {rng.choice(NOUNS)}"


def generate_dataset():
    rng = np.random.default_rng(42)
    rows = []

    for content_type, n in [("Movie", MOVIES_N), ("TV Show", SHOWS_N)]:
        genres_pool  = GENRES_MOVIE  if content_type == "Movie" else GENRES_SHOW
        genres_w     = GENRES_MOVIE_WEIGHTS if content_type == "Movie" else GENRES_SHOW_WEIGHTS
        country_pool = COUNTRIES
        country_w    = COUNTRY_WEIGHTS_MOVIE if content_type == "Movie" else COUNTRY_WEIGHTS_SHOW

        # Normalizar pesos
        genres_w  = np.array(genres_w) / np.sum(genres_w)
        country_w = np.array(country_w) / np.sum(country_w)

        ratings_pool, ratings_w = RATINGS[content_type]
        ratings_w = np.array(ratings_w) / np.sum(ratings_w)

        for _ in range(n):
            release_year = int(rng.choice(
                range(1940, 2024),
                p=_year_dist(rng, 1940, 2024, content_type)
            ))

            # date_added entre release_year e 2023
            add_year  = int(min(rng.integers(max(2008, release_year), 2024), 2023))
            add_month = int(rng.integers(1, 13))
            add_day   = int(rng.integers(1, 29))
            date_added = f"{add_month:02d}/{add_day:02d}/{add_year}"

            n_genres = int(rng.integers(1, 4))
            genres = ", ".join(rng.choice(genres_pool, size=n_genres, replace=False, p=genres_w))

            n_countries = int(rng.integers(1, 3 if content_type == "Movie" else 2))
            countries = ", ".join(rng.choice(country_pool, size=n_countries, replace=False, p=country_w))

            if content_type == "Movie":
                duration = f"{int(rng.integers(45, 181))} min"
            else:
                seasons = int(rng.choice([1,2,3,4,5,6,7,8,9,10],
                                          p=[0.40,0.22,0.13,0.08,0.06,0.04,0.03,0.02,0.01,0.01]))
                duration = f"{seasons} Season{'s' if seasons > 1 else ''}"

            rows.append({
                "show_id"     : f"s{len(rows)+1}",
                "type"        : content_type,
                "title"       : random_title(rng),
                "director"    : rng.choice(DIRECTORS) if rng.random() > 0.15 else np.nan,
                "country"     : countries,
                "date_added"  : date_added,
                "release_year": release_year,
                "rating"      : rng.choice(ratings_pool, p=ratings_w),
                "duration"    : duration,
                "listed_in"   : genres,
            })

    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
    return df


def _year_dist(rng, start, end, content_type):
    years = np.arange(start, end)
    if content_type == "Movie":
        # Pico nos anos 2010-2020
        weights = np.exp(-0.5 * ((years - 2016) / 8) ** 2)
        weights[:years.tolist().index(1990)] *= 0.1
    else:
        weights = np.exp(-0.5 * ((years - 2018) / 5) ** 2)
        weights[:years.tolist().index(2000)] *= 0.05
    weights /= weights.sum()
    return weights


if __name__ == "__main__":
    df = generate_dataset()
    df.to_csv("data/netflix_titles.csv", index=False)
    print(f"Dataset gerado: {len(df)} títulos")
    print(df.head())
