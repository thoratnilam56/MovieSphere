import pandas as pd

MOVIES_PATH = "ml-latest/movies.csv"
RATINGS_PATH = "ml-latest/ratings.csv"


# 1. Load movie information
movies = pd.read_csv(MOVIES_PATH)

print("\n========== DATASET OVERVIEW ==========")
print("Total movies:", len(movies))
print("Unique movie IDs:", movies["movieId"].nunique())


# 2. Analyse movie genres
genres = movies["genres"].str.split("|").explode()

print("\n========== TOP 10 MOVIE GENRES ==========")
print(genres.value_counts().head(10))


# 3. Process ratings in chunks
rating_counts = pd.Series(dtype="int64")
movie_rating_counts = pd.Series(dtype="int64")
movie_rating_sums = pd.Series(dtype="float64")

total_ratings = 0

for chunk in pd.read_csv(RATINGS_PATH, chunksize=1_000_000):

    total_ratings += len(chunk)

    # Rating distribution
    current_counts = chunk["rating"].value_counts()
    rating_counts = rating_counts.add(
        current_counts, fill_value=0
    )

    # Number of ratings per movie
    current_movie_counts = chunk.groupby("movieId")["rating"].count()
    movie_rating_counts = movie_rating_counts.add(
        current_movie_counts, fill_value=0
    )

    # Sum of ratings per movie
    current_movie_sums = chunk.groupby("movieId")["rating"].sum()
    movie_rating_sums = movie_rating_sums.add(
        current_movie_sums, fill_value=0
    )


# 4. Rating distribution
print("\n========== RATING DISTRIBUTION ==========")
print(rating_counts.sort_index())

print("\nTotal ratings processed:", total_ratings)


# 5. Top 10 most-rated movies
top_movies = movie_rating_counts.sort_values(
    ascending=False
).head(10)

top_movies = top_movies.rename("rating_count").reset_index()
top_movies = top_movies.merge(movies, on="movieId")

print("\n========== TOP 10 MOST-RATED MOVIES ==========")
print(top_movies[["title", "rating_count"]].to_string(index=False))


# 6. Top-rated movies with at least 100 ratings
movie_summary = pd.DataFrame({
    "movieId": movie_rating_counts.index,
    "rating_count": movie_rating_counts.values,
    "rating_sum": movie_rating_sums.values
})

movie_summary["average_rating"] = (
    movie_summary["rating_sum"] /
    movie_summary["rating_count"]
)

qualified_movies = movie_summary[
    movie_summary["rating_count"] >= 100
]

top_rated = qualified_movies.sort_values(
    "average_rating", ascending=False
).head(10)

top_rated = top_rated.merge(movies, on="movieId")

print("\n========== TOP 10 HIGHLY RATED MOVIES ==========")
print(
    top_rated[
        ["title", "average_rating", "rating_count"]
    ].to_string(index=False)
)
