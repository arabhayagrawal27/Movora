
import pickle
import requests
import streamlit as st
import os

# -----------------------------------
# 1. PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="Movora",
    page_icon="🎬",
    layout="wide"
)

FALLBACK_POSTER = "https://placehold.co/500x750/171923/FFFFFF?text=No+Poster"
TMDB_IMAGE_URL = "https://image.tmdb.org/t/p/w500/"

# Get API key securely
try:
    API_KEY = st.secrets.get("TMDB_API_KEY", "")
except Exception:
    API_KEY = os.getenv("TMDB_API_KEY", "")


# -----------------------------------
# 2. CUSTOM CSS
# -----------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0b0d14;
    color: #ffffff;
}

header[data-testid="stHeader"] {
    background-color: #0b0d14;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

.nav-title {
    font-size: 30px;
    font-weight: 800;
    color: #ffffff;
}

.nav-title span {
    color: #e50945;
}

.hero {
    background: linear-gradient(110deg, #251327, #101522, #111827);
    padding: 45px;
    border-radius: 18px;
    margin-top: 20px;
    margin-bottom: 30px;
    border: 1px solid #292b3b;
}

.hero h1 {
    font-size: 42px;
    margin-bottom: 10px;
}

.hero p {
    color: #b6b8c5;
    font-size: 17px;
}

.section-title {
    font-size: 25px;
    font-weight: 750;
    margin-top: 30px;
    margin-bottom: 15px;
}

.movie-card {
    background: #171a25;
    padding: 12px;
    border-radius: 14px;
    border: 1px solid #292d3b;
    min-height: 120px;
}

.movie-card h4 {
    font-size: 15px;
    min-height: 40px;
}

.score {
    color: #20d6a0;
    font-weight: bold;
    font-size: 14px;
}

.info-card {
    background: #171a25;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #292d3b;
    margin-bottom: 12px;
}

.info-label {
    color: #a0a3b1;
    font-size: 13px;
}

.info-value {
    color: white;
    font-size: 21px;
    font-weight: bold;
}

.overview {
    color: #c4c6d0;
    font-size: 15px;
    line-height: 1.7;
}

div.stButton > button {
    background: linear-gradient(90deg, #e50945, #a90045);
    color: white;
    border: none;
    border-radius: 9px;
    padding: 10px 25px;
    font-weight: bold;
    width: 100%;
}

div.stButton > button:hover {
    background: #ff285e;
    color: white;
    border: none;
}

div[data-baseweb="select"] {
    background-color: #171a25;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# -----------------------------------
# 3. LOAD MOVIE DATA
# -----------------------------------

@st.cache_data
def load_data():

    movies_df = pickle.load(open("movie_list.pkl", "rb"))

    similarity_matrix = pickle.load(open("similarity.pkl", "rb"))

    return movies_df, similarity_matrix


movies, similarity = load_data()


# -----------------------------------
# 4. TMDB API FUNCTIONS
# -----------------------------------

@st.cache_data(show_spinner=False)
def fetch_movie_details(movie_id, api_key):

    if not api_key:
        return {}

    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    params = {
        "api_key": api_key,
        "append_to_response": "credits"
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=8
        )

        response.raise_for_status()

        return response.json()

    except requests.RequestException:
        return {}


def fetch_poster(movie_id):

    data = fetch_movie_details(movie_id, API_KEY)

    poster_path = data.get("poster_path")

    if poster_path:
        return TMDB_IMAGE_URL + poster_path.lstrip("/")

    return FALLBACK_POSTER


# -----------------------------------
# 5. RECOMMENDATION FUNCTION
# -----------------------------------

def recommend(movie_title):

    matches = movies[movies["title"] == movie_title]

    if matches.empty:
        return []

    # Get index of selected movie
    index = matches.index[0]

    # Get similarity scores
    distances = list(enumerate(similarity[index]))

    # Sort from highest similarity to lowest
    distances = sorted(
        distances,
        reverse=True,
        key=lambda x: x[1]
    )

    recommendations = []

    # Skip first movie because it is the selected movie
    for movie_index, score in distances[1:6]:

        row = movies.iloc[movie_index]

        # Get movie ID
        if "movie_id" in movies.columns:
            movie_id = row["movie_id"]
        else:
            movie_id = row["id"]

        movie_name = row["title"]

        poster = fetch_poster(movie_id)

        recommendations.append({
            "title": movie_name,
            "poster": poster,
            "score": float(score) * 100
        })

    return recommendations


# -----------------------------------
# 6. MOVIE DETAILS SECTION
# -----------------------------------

def show_movie_details(movie_title):

    selected_row = movies[movies["title"] == movie_title].iloc[0]

    if "movie_id" in movies.columns:
        movie_id = selected_row["movie_id"]
    else:
        movie_id = selected_row["id"]

    details = fetch_movie_details(movie_id, API_KEY)

    if not details:

        st.warning(
            "Movie details are unavailable. "
            "Please check your TMDB API key and internet connection."
        )
        return

    # Basic movie information
    poster_path = details.get("poster_path")

    poster = (
        TMDB_IMAGE_URL + poster_path.lstrip("/")
        if poster_path else FALLBACK_POSTER
    )

    title = details.get("title", movie_title)

    overview = details.get("overview") or "No overview available."

    rating = details.get("vote_average", 0)

    popularity = details.get("popularity", 0)

    runtime = details.get("runtime") or 0

    release_date = details.get("release_date", "N/A")

    genres = [
        genre["name"]
        for genre in details.get("genres", [])
    ]

    # Get cast and director
    credits = details.get("credits", {})

    cast = credits.get("cast", [])

    crew = credits.get("crew", [])

    director = "Not available"

    for person in crew:

        if person.get("job") == "Director":

            director = person["name"]
            break

    cast_names = [
        person["name"]
        for person in cast[:5]
    ]

    # Display movie information
    st.markdown(
        '<div class="section-title">Movie Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns([1, 2.5])

    with col1:

        st.image(poster, use_container_width=True)

    with col2:

        st.markdown(f"## {title}")

        st.markdown(
            f'<p class="overview">{overview}</p>',
            unsafe_allow_html=True
        )

        st.write("🎭 **Genres:**", ", ".join(genres) if genres else "N/A")

        st.write("🎬 **Director:**", director)

        st.write("⭐ **TMDB Rating:**", f"{rating:.1f}/10")

        st.write("🔥 **Popularity:**", f"{popularity:.1f}")

        st.write("📅 **Release Date:**", release_date)

        st.write("⏱️ **Runtime:**", f"{runtime} minutes" if runtime else "N/A")

        st.write(
            "👥 **Top Cast:**",
            ", ".join(cast_names) if cast_names else "N/A"
        )

        st.markdown(
            f"[View on TMDB](https://www.themoviedb.org/movie/{movie_id})"
        )


# -----------------------------------
# 7. NAVIGATION BAR
# -----------------------------------

st.markdown("""
<div style="
    display:flex;
    align-items:center;
    justify-content:space-between;
    width:100%;
    padding:15px 5px;
    margin-bottom:20px;
">
    <div style="
        font-size:32px;
        font-weight:900;
        color:white;
        white-space:nowrap;
    ">
        🎬 Movora<span style="color:#e50945;"></span>
    </div>


</div>
""", unsafe_allow_html=True)

page = st.radio(
    "Navigation",
    ["Home", "Discover"],
    horizontal=True,
    label_visibility="collapsed"
)

st.divider()


# -----------------------------------
# 8. HOME PAGE
# -----------------------------------

if page == "Home":

    

    st.markdown(
        '<div class="section-title">Find Your Movie</div>',
        unsafe_allow_html=True
    )

    selected_movie = st.selectbox(
        "Search or select a movie",
        movies["title"].dropna().unique(),
        index=None,
        placeholder="Search for a movie..."
    )

    if st.button("Explore Movie"):

        if selected_movie:

            st.session_state["selected_movie"] = selected_movie

            st.session_state["show_results"] = True

        else:

            st.warning("Please select a movie first.")

    # Display results after button click
    if st.session_state.get("show_results", False):

        movie_title = st.session_state["selected_movie"]

        st.divider()

        show_movie_details(movie_title)

        st.markdown(
            '<div class="section-title">Recommended For You ✨</div>',
            unsafe_allow_html=True
        )

        with st.spinner("Finding movies you may enjoy..."):

            recommendations = recommend(movie_title)

        if recommendations:

            cols = st.columns(5)

            for col, movie in zip(cols, recommendations):

                with col:

                    st.image(
                        movie["poster"],
                        use_container_width=True
                    )

                    st.markdown(
                        f'<div class="movie-card">'
                        f'<h4>{movie["title"]}</h4>'
                        f'<p class="score">'
                        f'✦ {movie["score"]:.1f}% Similarity'
                        f'</p>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

        else:

            st.info("No recommendations found.")


# -----------------------------------
# 9. DISCOVER PAGE
# -----------------------------------

elif page == "Discover":

    st.markdown("""
  
    """, unsafe_allow_html=True)

    discover_movie = st.selectbox(
        "Choose a movie to explore",
        movies["title"].dropna().unique(),
        index=None,
        placeholder="Search movies..."
    )

    if st.button("View Movie Details"):

        if discover_movie:

            st.session_state["discover_movie"] = discover_movie

        else:

            st.warning("Please select a movie.")

    if st.session_state.get("discover_movie"):

        show_movie_details(
            st.session_state["discover_movie"]
        )


