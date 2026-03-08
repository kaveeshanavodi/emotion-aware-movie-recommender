# Emotion-Aware Movie Recommender

A full-stack movie recommendation system that suggests movies based on user mood and movie similarity.

## Features

- Content-based movie recommendation
- Mood-aware filtering
- Explainable recommendations
- FastAPI backend
- JavaScript frontend interface

## Tech Stack

Backend:
- Python
- FastAPI
- Scikit-learn
- Pandas

Frontend:
- HTML
- CSS
- JavaScript

## How it Works

1. User selects a movie and mood
2. Frontend sends request to FastAPI API
3. Recommendation engine computes similarity
4. Mood-aware scoring ranks results
5. Results displayed with explanation

## Run the Project

Start backend:
- uvicorn api:app --reload

Start frontend:
- py -m http.server 5500 -d frontend


Open:
http://127.0.0.1:5500


## Example

Input:
Movie: Inception  
Mood: Sad

Output:
- Don Jon
- (500) Days of Summer
- The Prestige
- Looper

## Project Structure
frontend/
src/
notebooks/
outputs/
api.py

Built as a machine learning web application project.