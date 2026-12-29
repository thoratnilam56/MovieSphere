
import pandas as pd


class PopularMovies:

    def __init__(self, movies, ratings_path="ml-latest/ratings.csv"):

        self.movies = movies.copy()
        self.ratings_path = ratings_path

        # Minimum number of ratings required
        self.min_votes = 500

        # Calculate movie popularity once
        self.popular_movies = self._calculate_popularity()

    def _calculate_popularity(self):

        print("\nCalculating popular movies from MovieLens...")

        # Read ratings in chunks to reduce memory usage
        rating_sums = pd.Series(dtype="float64")
        rating_counts = pd.Series(dtype="float64")

        for chunk in pd.read_csv(
            self.ratings_path,
            usecols=["movieId", "rating"],
            dtype={
                "movieId": "int32",
                "rating": "float32"
            },
            chunksize=1_000_000
        ):

            # Calculate rating sum and count
            chunk_sums = chunk.groupby("movieId")["rating"].sum()
            chunk_counts = chunk.groupby("movieId")["rating"].count()

            # Accumulate chunk results
            rating_sums = rating_sums.add(
                chunk_sums,
                fill_value=0
            )

            rating_counts = rating_counts.add(
                chunk_counts,
                fill_value=0
            )

        # Create rating summary
        ratings_summary = pd.DataFrame({
            "movieId": rating_counts.index.astype("int64"),
            "rating_count": rating_counts.values,
            "rating_sum": rating_sums.values
        })

        # Calculate average rating
        ratings_summary["average_rating"] = (
            ratings_summary["rating_sum"] /
            ratings_summary["rating_count"]
        )

        # Calculate global average rating
        global_average = (
            ratings_summary["rating_sum"].sum() /
            ratings_summary["rating_count"].sum()
        )

        # Merge movie information with ratings
        popular = self.movies.merge(
            ratings_summary,
            on="movieId",
            how="inner"
        )

        # Minimum rating threshold
        popular = popular[
            popular["rating_count"] >= self.min_votes
        ].copy()

        # Bayesian weighted rating
        v = popular["rating_count"]
        R = popular["average_rating"]
        m = self.min_votes
        C = global_average

        popular["popularity_score"] = (
            (v / (v + m)) * R +
            (m / (v + m)) * C
        )

        # Sort by popularity score
        popular = popular.sort_values(
            by=["popularity_score", "rating_count"],
            ascending=[False, False]
        )

        print("Popular movies calculated successfully.")
        print("Total eligible movies:", len(popular))

        return popular.reset_index(drop=True)

    # Get overall popular movies
    def get_popular_movies(self, limit=10):

        result = self.popular_movies.head(limit).copy()

        return result[
            [
                "movieId",
                "title",
                "genres",
                "average_rating",
                "rating_count",
                "popularity_score"
            ]
        ]

    # Get movies belonging to a particular genre
    def get_movies_by_genre(self, genre, limit=20):

        genre = genre.strip().casefold()

        # Filter movies by genre
        genre_movies = self.popular_movies[
            self.popular_movies["genres"].apply(
                lambda genres: genre in [
                    item.strip().casefold()
                    for item in str(genres).split("|")
                ]
            )
        ].copy()

        # Return highest-ranked movies
        result = genre_movies.head(limit)

        return result[
            [
                "movieId",
                "title",
                "genres",
                "average_rating",
                "rating_count",
                "popularity_score"
            ]
        ]
