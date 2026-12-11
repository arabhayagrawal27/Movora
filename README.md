# 🎬 Movora

A movie recommendation system that suggests similar movies using Machine Learning and NLP. Movora uses movie metadata such as genres, keywords, cast, crew, and overview from the TMDB 5000 dataset to find and recommend related movies. The project is built with Streamlit for an interactive web interface and uses the TMDB API to fetch movie posters dynamically.



🔗 **Live Demo:** [Open Movora on Streamlit](https://movora-app.streamlit.app/)

## ✨ Features

* Movie recommendations based on content similarity (`similarity.pkl`)
* Fast inference using precomputed similarity matrices and cleaned movie records (`movie_list.pkl`)
* Modern and interactive Streamlit interface (`app.py`)
* Movie posters fetched dynamically using the TMDB API
* Secure API key handling via Streamlit Secrets (`TMDB_API_KEY`)
* Large ML artifacts managed cleanly using Git LFS
* Complete data preprocessing and model-building Jupyter Notebook (`Movie-recommendation.ipynb`)

## 🏗️ How It Works

1. Movie data is cleaned and processed.
2. Key metadata like genres, keywords, cast, crew, and overview are combined into tags.
3. Stop words are removed and tags are converted into numerical vectors using CountVectorizer.
4. Cosine Similarity is used to compute similarity scores and find the most related movies.
5. TMDB API is used to fetch movie posters dynamically for the recommendations.




## 📸 Screenshots

### Homepage
![Movora Homepage](Screenshots/homepage.png)

### Overview
![Movora Overview](Screenshots/overview.png)

### Recommendations
![Movora Recommendations](Screenshots/recommendation.png)


## 🚀 Installation

1. Clone the repository and pull Git LFS files:
   `git clone https://github.com/arbhayagrawal27/Movora.git && cd Movora && git lfs pull`

2. Install required libraries:
   `pip install -r requirements.txt`

3. Configure TMDB API key: Create `.streamlit/secrets.toml` locally (do not commit it to GitHub) and add `TMDB_API_KEY = "your_tmdb_api_key_here"`.

4. Run the Streamlit app:
   `streamlit run app.py`

## 🛠️ Technologies Used

* Python
* Pandas
* NumPy
* Scikit-Learn
* Streamlit
* TMDB API
* Git LFS

## 📁 Required Files

    Movora/
    │
    ├── .streamlit/
    │   └── config.toml
    ├── screenshot/
    │   ├── homepage.png
    │   ├── overview.png
    │   └── recommendation.png
    ├── app.py
    ├── movie_list.pkl
    ├── similarity.pkl
    ├── tmdb_5000_movies.csv
    ├── tmdb_5000_credits.csv
    ├── Movie-recommendation.ipynb
    └── requirements.txt



##  Dataset & Credits

* Dataset: [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/tmdb/tmdb-movie-metadata) on Kaggle (`tmdb_5000_movies.csv` and `tmdb_5000_credits.csv`).
* Movie posters and metadata lookup powered by the [TMDB API](https://www.themoviedb.org/). This product uses the TMDB API but is not endorsed or certified by TMDB.






## 🎬 Developed By

* [Arabhay Agrawal](https://github.com/arbhayagrawal27)