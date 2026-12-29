
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from app.preprocessing import preprocess_movies


def create_movie_vectors():

    # Load preprocessed movies
    movies = preprocess_movies()

    # Initialize TF-IDF
    tfidf = TfidfVectorizer()

    # Convert movie genres into numerical vectors
    movie_vectors = tfidf.fit_transform(
        movies["genres_text"]
    )

    print("\n========== TF-IDF RESULTS ==========")

    print("Total movies:", len(movies))
    print("Total genre features:", len(tfidf.get_feature_names_out()))

    print("\nVector shape:", movie_vectors.shape)

    print("\nGenre features:")
    print(tfidf.get_feature_names_out())

    return movies, movie_vectors, tfidf


if __name__ == "__main__":

    movies, movie_vectors, tfidf = create_movie_vectors()

    # Display vector for first movie
    print("\nFirst movie:", movies.iloc[0]["title"])

    print("\nFirst movie TF-IDF vector:")
    print(movie_vectors[0].toarray())
