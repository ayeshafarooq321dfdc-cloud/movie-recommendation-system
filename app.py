
import streamlit as st
import pandas as pd
import ast

st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬"
)

st.title("🎬 Movie Recommendation System")
st.write("Select a genre to get 5 movie recommendations.")

@st.cache_data
def load_movies():
    df = pd.read_csv("tmdb_5000_movies.csv")

    def extract_genres(genre):
        try:
            data = ast.literal_eval(genre)
            return [g["name"] for g in data]
        except:
            return []

    df["genre_names"] = df["genres"].apply(extract_genres)
    return df

movies = load_movies()

all_genres = sorted(set(
    genre
    for genre_list in movies["genre_names"]
    for genre in genre_list
))

selected_genre = st.selectbox(
    "Choose Movie Category",
    all_genres
)

if st.button("Recommend Movies"):

    results = movies[
        movies["genre_names"].apply(
            lambda genres: selected_genre in genres
        )
    ]

    results = results.sort_values(
        "popularity",
        ascending=False
    ).drop_duplicates("original_title").head(5)

    st.success(f"Top 5 {selected_genre} Movies")

    for i, (_, movie) in enumerate(results.iterrows(), 1):
        st.subheader(f"{i}. {movie['original_title']}")
        st.write(movie["overview"])
