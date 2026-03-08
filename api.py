from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.recommender import MovieRecommender

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500", "http://localhost:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rec = MovieRecommender()


@app.get("/")
def root():
    return {"message": "Movie Recommender API running"}


@app.get("/movies")
def get_movies():
    return {"movies": rec.get_movies()}


@app.get("/recommend")
def recommend(title: str, mood: str = "happy", top_n: int = 10):
    return rec.recommend_mood_explain(title=title, mood=mood, top_n=top_n)