import pandas as pd
import re

MOVIES_PATH = "ml-latest/movies.csv"


def preprocess_movies():

    # Load original dataset
    movies = pd.read_csv(MOVIES_PATH)

    # Remove duplicate movie records
    movies = movies.drop_duplicates(subset="movieId")

    # Extract release year from movie title
    def extract_year(title):
        match = re.search(r"\((\d{4})\)\s*$", str(title))

        if match:
            return int(match.group(1))

        return None

    movies["year"] = movies["title"].apply(extract_year)

    # Remove year from movie title
    movies["clean_title"] = movies["title"].str.replace(
        r"\s*\(\d{4}\)\s*$",
        "",
        regex=True
    ).str.strip()

    # Clean movie genres
    movies["genres"] = movies["genres"].fillna("")

    movies["genres"] = movies["genres"].replace(
        "(no genres listed)", ""
    )

    # Convert genre separators into spaces
    movies["genres_text"] = movies["genres"].str.replace(
        "|", " ", regex=False
    )

    # Remove unnecessary spaces
    movies["genres_text"] = movies["genres_text"].str.strip()

    return movies


if __name__ == "__main__":

    movies = preprocess_movies()

    print("\n========== PREPROCESSED MOVIES ==========")

    print(
        movies[
            ["movieId", "title", "clean_title", "year", "genres_text"]
        ].head(10)
    )

    print("\nTotal movies:", len(movies))

    print("\nMissing values:")
    print(movies.isnull().sum())

    print("\nDuplicate movie IDs:", movies["movieId"].duplicated().sum())
