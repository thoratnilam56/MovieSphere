
import pandas as pd

# Dataset paths
MOVIES_PATH = "ml-latest/movies.csv"
RATINGS_PATH = "ml-latest/ratings.csv"


def load_movies():
    movies = pd.read_csv(MOVIES_PATH)
    return movies


def load_ratings():
    ratings = pd.read_csv(RATINGS_PATH)
    return ratings


if __name__ == "__main__":

    movies = load_movies()
    ratings = load_ratings()

    print("\n--- MOVIES DATASET ---")
    print(movies.head())

    print("\n--- RATINGS DATASET ---")
    print(ratings.head())

    print("\nMovies Shape:", movies.shape)
    print("Ratings Shape:", ratings.shape)

    print("\nMissing Values in Movies:")
    print(movies.isnull().sum())

    print("\nMissing Values in Ratings:")
    print(ratings.isnull().sum())
