
import streamlit as st
import pickle

# Load trained model
movies = pickle.load(open("movies.pkl", "rb"))
similarity = pickle.load(open("similarity.pkl", "rb"))

# Website title
st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 Movie Recommendation System")
st.write("Find movies similar to your favourite movie!")

# Movie selection dropdown
movie_list = movies["title"].dropna().tolist()

selected_movie = st.selectbox(
    "Select your favourite movie:",
    movie_list
)

# Recommendation function
def recommend(movie):
    movie_index = movies[movies["title"] == movie].index[0]

    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for i in movie_list:
        recommendations.append(movies.iloc[i[0]])

    return recommendations

# Recommend button
if st.button("Recommend Movies 🎥"):

    recommendations = recommend(selected_movie)

    st.subheader("Recommended Movies")

    for movie in recommendations:
        st.markdown("---")
        st.subheader("🍿 " + movie["title"])

        if "overview" in movie and isinstance(movie["overview"], str):
            st.write(movie["overview"])
