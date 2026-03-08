import ast
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def to_list(x):
    if x is None:
        return []
    if isinstance(x, list):
        return x
    if isinstance(x, str):
        try:
            return ast.literal_eval(x)
        except Exception:
            return []
    return []


def clean_tokens(tokens):
    return [str(t).lower().replace(" ", "") for t in tokens]


def imdb_weighted_rating(row, m, C):
    v = row["vote_count"]
    R = row["vote_average"]
    return (v / (v + m) * R) + (m / (v + m) * C)


def genre_overlap_score(g1, g2):
    s1, s2 = set(g1), set(g2)
    if not s1 or not s2:
        return 0.0
    return len(s1 & s2) / len(s1 | s2)


def minmax(series):
    s = series.astype(float)
    mn, mx = s.min(), s.max()
    if mx == mn:
        return pd.Series(np.zeros(len(s)), index=s.index)
    return (s - mn) / (mx - mn)


mood_to_genres = {
    "happy": ["Comedy", "Family", "Animation"],
    "sad": ["Drama", "Romance"],
    "adventurous": ["Adventure", "Action", "Fantasy"],
    "romantic": ["Romance", "Drama"],
    "scared": ["Horror", "Thriller"],
    "thoughtful": ["Science Fiction", "Mystery"],
}


def mood_score(movie_genres, mood):
    target = mood_to_genres.get(str(mood).lower(), [])
    if not target:
        return 0.0

    s_movie = set([g.lower() for g in movie_genres])
    s_target = set([g.lower() for g in target])

    if not s_movie:
        return 0.0

    return len(s_movie & s_target) / len(s_target)


def explain_recommendation(row, mood, popularity_median):
    reasons = []

    if row["sim"] > 0.05:
        reasons.append("Similar story/theme")

    if row["mood_score"] > 0:
        reasons.append(f"Matches '{mood}' mood")

    if row["vote_average"] >= 7:
        reasons.append("Highly rated")

    if row["popularity"] > popularity_median:
        reasons.append("Popular movie")

    return ", ".join(reasons)


class MovieRecommender:
    def __init__(self):
        self.df = pd.read_csv("outputs/movies_clean.csv")
        self.cosine_sim = None
        self.indices = None
        self.popularity_median = None
        self._prepare_data()

    def _prepare_data(self):
        self.df["genres_list"] = self.df["genres_list"].apply(to_list)
        self.df["keywords_list"] = self.df["keywords_list"].apply(to_list)
        self.df["top_cast"] = self.df["top_cast"].apply(to_list)

        self.df["overview"] = self.df["overview"].fillna("")
        self.df["runtime"] = pd.to_numeric(self.df["runtime"], errors="coerce")

        self.df["genres_clean"] = self.df["genres_list"].apply(clean_tokens)
        self.df["keywords_clean"] = self.df["keywords_list"].apply(clean_tokens)
        self.df["cast_clean"] = self.df["top_cast"].apply(clean_tokens)
        self.df["director_clean"] = (
            self.df["director"].fillna("").astype(str).str.lower().str.replace(" ", "", regex=False)
        )

        self.df["soup"] = (
            self.df["overview"].str.lower()
            + " " + self.df["genres_clean"].apply(lambda x: " ".join(x))
            + " " + self.df["keywords_clean"].apply(lambda x: " ".join(x))
            + " " + self.df["cast_clean"].apply(lambda x: " ".join(x))
            + " " + self.df["director_clean"]
        )

        tfidf = TfidfVectorizer(stop_words="english", max_features=50000)
        tfidf_matrix = tfidf.fit_transform(self.df["soup"])
        self.cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

        C = self.df["vote_average"].mean()
        m = self.df["vote_count"].quantile(0.70)
        self.df["wr"] = self.df.apply(lambda row: imdb_weighted_rating(row, m, C), axis=1)

        self.indices = pd.Series(self.df.index, index=self.df["title"]).drop_duplicates()
        self.popularity_median = self.df["popularity"].median()

    def get_movies(self):
        return sorted(self.df["title"].dropna().unique().tolist())

    def recommend_mood_explain(
        self,
        title,
        mood,
        top_n=10,
        min_vote_count=200,
        max_runtime=None,
        w_sim=0.50,
        w_wr=0.20,
        w_genre=0.10,
        w_pop=0.05,
        w_mood=0.15,
        pool_size=300,
    ):
        if title not in self.indices:
            return {"error": f"'{title}' not found."}

        idx = self.indices[title]

        sim_scores = list(enumerate(self.cosine_sim[idx]))
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)

        candidates = [i for i, s in sim_scores[1:pool_size + 1]]
        cand = self.df.loc[candidates].copy()
        cand["sim"] = [s for _, s in sim_scores[1:pool_size + 1]]

        if min_vote_count is not None:
            cand = cand[cand["vote_count"] >= min_vote_count]

        if max_runtime is not None:
            cand = cand[(cand["runtime"].isna()) | (cand["runtime"] <= max_runtime)]

        if len(cand) == 0:
            return {"error": "No results after filtering."}

        base_genres = self.df.loc[idx, "genres_list"]
        cand["genre_score"] = cand["genres_list"].apply(lambda g: genre_overlap_score(base_genres, g))
        cand["mood_score"] = cand["genres_list"].apply(lambda g: mood_score(g, mood))

        cand["sim_n"] = minmax(cand["sim"])
        cand["wr_n"] = minmax(cand["wr"])
        cand["pop_n"] = minmax(cand["popularity"])
        cand["genre_n"] = minmax(cand["genre_score"])
        cand["mood_n"] = minmax(cand["mood_score"])

        cand["final_score"] = (
            w_sim * cand["sim_n"]
            + w_wr * cand["wr_n"]
            + w_genre * cand["genre_n"]
            + w_pop * cand["pop_n"]
            + w_mood * cand["mood_n"]
        )

        cand = cand.sort_values("final_score", ascending=False).head(top_n).copy()

        cand["reason"] = cand.apply(
            lambda row: explain_recommendation(row, mood, self.popularity_median),
            axis=1
        )

        results = cand[
            ["title", "final_score", "vote_average", "vote_count", "popularity", "runtime", "release_date", "reason"]
        ].to_dict(orient="records")

        return {"results": results}