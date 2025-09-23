import streamlit as st
import pickle 
import pandas as pd
import requests
import os
import gdown

SIM_FILE = "similarity.pkl"

# Download from Google Drive if not present
if not os.path.exists(SIM_FILE):
    url = "https://drive.google.com/uc?id=1zYPsZBOwCNLpNLE8ckn4uC050Ta8vg-E"  # replace with your FILE_ID
    gdown.download(url, SIM_FILE, quiet=False)

# Load the file
with open(SIM_FILE, "rb") as f:
    similarity = pickle.load(f)

BASE_DIR = os.path.dirname(__file__)

movies = pickle.load(open(os.path.join(BASE_DIR, "movies.pkl"), "rb"))

API_KEY = "bd7bf00"
def fetch_omdb_poster(movie_title):
    """Fetch poster URL from OMDb using movie title."""
    try:
        url = f"http://www.omdbapi.com/?apikey={API_KEY}&t={movie_title}"

        resp = requests.get(url)
        data = resp.json()
        if data.get('Response') == 'True' and data.get('Poster') and data.get('Poster') != "N/A":
            return data.get('Poster')
        else:
            return "https://via.placeholder.com/500x750.png?text=No+Image"
    except Exception as e:
        print("Error fetching from OMDb:", e)
        return "https://via.placeholder.com/500x750.png?text=No+Image"


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
    
    recommended_movies = []
    recommended_posters = []
    for i in movies_list:
        title = movies.iloc[i[0]].title   # ✅ this is the movie_title
        recommended_movies.append(title)
        poster = fetch_omdb_poster(title) # pass title into function
        recommended_posters.append(poster)
    return recommended_movies, recommended_posters


#movies = pickle.load(open('movies.pkl','rb'))

movies_titles = movies['title'].values


#similarity = pickle.load(open('similarity.pkl','rb'))

st.title('Movie Recommender System')

option = st.selectbox("Search movies:", movies_titles)


if st.button('Recommend'):
    names, posters = recommend(option)
    cols = st.columns(5)
    for idx, col in enumerate(cols):
        with col:
            st.text(names[idx])
            st.image(posters[idx])