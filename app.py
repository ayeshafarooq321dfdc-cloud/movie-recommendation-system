import streamlit as st
import pandas as pd
import ast
import requests
from urllib.parse import quote_plus

# -------------------------------
# PAGE SETTINGS
# -------------------------------

st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

# -------------------------------
# TMDB API KEY
# -------------------------------

TMDB_API_KEY = st.secrets.get("TMDB_API_KEY", "")

# -------------------------------
# LOAD MOVIE DATA
# -------------------------------

@st.cache_data
def load_movies():

    df = pd.read_csv("tmdb_5000_movies.csv")

    credits = pd.read_csv("credits_small.csv")

    df = df.merge(
        credits,
        left_on="id",
        right_on="movie_id",
        how="left"
    )

    def extract_genres(genre):

        try:
            data = ast.literal_eval(genre)

            return [
                item["name"]
                for item in data
            ]

        except (ValueError, SyntaxError, TypeError):
            return []

    df["genre_names"] = df["genres"].apply(extract_genres)

    return df


# -------------------------------
# GET MOVIE POSTER
# -------------------------------

def get_poster(movie_id):

    if not TMDB_API_KEY:
        return None

    url = f"https://api.themoviedb.org/3/movie/{int(movie_id)}"

    try:

        response = requests.get(
            url,
            params={"api_key": TMDB_API_KEY},
            timeout=10
        )

        response.raise_for_status()

        data = response.json()

        poster_path = data.get("poster_path")

        if poster_path:

            return (
                "https://image.tmdb.org/t/p/w500"
                + poster_path
            )

    except requests.RequestException:
        return None

    return None


# -------------------------------
# TRAILER LINK
# -------------------------------

def get_trailer_link(movie_name):

    query = quote_plus(
        movie_name + " official trailer"
    )

    return (
        "https://www.youtube.com/results?search_query="
        + query
    )


# -------------------------------
# FULL MOVIE SEARCH LINK
# -------------------------------

def get_full_movie_link(movie_name):

    query = quote_plus(
        movie_name + " full movie legal streaming Pakistan"
    )

    return (
        "https://www.google.com/search?q="
        + query
    )


# -------------------------------
# WEBSITE TITLE
# -------------------------------

st.title("🎬 Movie Recommendation System")

st.write(
    "Select your favorite movie genre "
    "and discover recommended movies."
)

if not TMDB_API_KEY:

    st.warning(
        "TMDB API key missing. "
        "Please add TMDB_API_KEY in Streamlit Secrets."
    )


# -------------------------------
# LOAD DATA
# -------------------------------

movies = load_movies()


# -------------------------------
# GENRE SELECTION
# -------------------------------

all_genres = sorted({

    genre
    for genre_list in movies["genre_names"]
    for genre in genre_list

})

if all_genres:

    selected_genre = st.selectbox(
        "🎭 Select Movie Genre",
        all_genres
    )

    # -------------------------------
    # RECOMMEND BUTTON
    # -------------------------------

    if st.button("Recommend Movies"):

        recommendations = movies[
            movies["genre_names"].apply(
                lambda genres: selected_genre in genres
            )
        ]

        recommendations = recommendations.sort_values(
            by="popularity",
            ascending=False
        )

        recommendations = recommendations.drop_duplicates(
            subset="original_title"
        )

        recommendations = recommendations.head(11)

        if recommendations.empty:

            st.warning("No movies found for this genre.")

        else:

            st.success(
                f"Top 5 {selected_genre} Movies Recommended!"
            )

            # -------------------------------
            # DISPLAY MOVIES
            # -------------------------------

            for i, (_, movie) in enumerate(
                recommendations.iterrows(),
                start=1
            ):

                movie_name = movie["original_title"]

                st.subheader(
                    f"{i}. {movie_name}"
                )

                col1, col2 = st.columns([1, 2])

                with col1:

                    poster = get_poster(movie["id"])

                    if poster:

                        st.image(
                            poster,
                            width=200
                        )

                    else:

                        st.write("Poster not available")

                with col2:

                    rating = movie["vote_average"]
                    cast = movie["cast"]
                    director = movie["director"]
                    overview = movie["overview"]

                    if pd.isna(rating):
                        rating = "Not available"

                    if pd.isna(cast):
                        cast = "Not available"

                    if pd.isna(director):
                        director = "Not available"

                    if pd.isna(overview):
                        overview = "Not available"

                    st.write("⭐ Rating:", rating, "/10")

                    st.write("🎭 Cast:", cast)

                    st.write("🎬 Director:", director)

                    st.write("📖 Overview:", overview)

                    # -------------------------------
                    # MOVIE WATCH LINKS
                    # -------------------------------

                    trailer_url = get_trailer_link(
                        movie_name
                    )

                    full_movie_url = get_full_movie_link(
                        movie_name
                    )

                    st.link_button(
                        "▶ Watch Trailer",
                        trailer_url
                    )

                    st.link_button(
                        "🍿 Find Full Movie",
                        full_movie_url
                    )

                st.divider()

else:

    st.error("No movie genres found in the dataset.")


# -------------------------------
# FOOTER
# -------------------------------

st.caption(
    "This product uses the TMDB API "
    "but is not endorsed or certified by TMDB."
)
