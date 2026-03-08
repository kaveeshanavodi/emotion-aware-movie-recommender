from src.recommender import MovieRecommender

rec = MovieRecommender()
result = rec.recommend_mood_explain("Inception", "sad", top_n=5)

print(result)