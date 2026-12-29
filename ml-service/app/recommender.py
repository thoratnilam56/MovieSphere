
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity

from app.vectorizer import create_movie_vectors


class MovieRecommender:

    def __init__(self):

        # Generate movie feature vectors
        self.movies, self.movie_vectors, self.tfidf = (
            create_movie_vectors()
        )

        # Create movie ID to row index mapping
        self.movie_indices = pd.Series(
            self.movies.index,
            index=self.movies["movieId"]
        ).to_dict()

    def recommend_movies(self, movie_title, top_n=10):

        # Clean user search input
        search_title = movie_title.strip().casefold()

        if not search_title:
            print("Please enter a movie title.")
            return pd.DataFrame()

        # Match the displayed title, including its release year, first.
        matched_movies = self.movies[
            self.movies["title"].str.casefold() == search_title
        ]

        # Also accept the year-free title used by movie search.
        if matched_movies.empty:
            matched_movies = self.movies[
                self.movies["clean_title"]
                .str.casefold() == search_title
            ]

        # If exact match is unavailable, search partially
        if matched_movies.empty:

            matched_movies = self.movies[
                self.movies["title"].str.contains(
                    movie_title,
                    case=False,
                    regex=False,
                    na=False
                )
            ]

        # Check if movie exists
        if matched_movies.empty:
            print("Movie not found!")
            return pd.DataFrame()

        # Handle multiple matching movies
        if len(matched_movies) > 1:

            print("\nMultiple movies found:")

            print(
                matched_movies[
                    ["movieId", "title"]
                ].head(20).to_string(index=False)
            )

            print("\nPlease enter a more specific movie title.")

            return pd.DataFrame()

        # Select matched movie
        movie = matched_movies.iloc[0]

        movie_id = movie["movieId"]

        print("\nSelected Movie:", movie["title"])

        # Find movie index
        movie_index = self.movie_indices.get(movie_id)

        if movie_index is None:
            print("Movie index not found!")
            return pd.DataFrame()

        # Calculate cosine similarity
        similarity_scores = cosine_similarity(
            self.movie_vectors[movie_index],
            self.movie_vectors
        ).flatten()

        # Sort movies by similarity score
        similar_indices = similarity_scores.argsort()[::-1]

        # Exclude the selected movie itself
        similar_indices = [
            index
            for index in similar_indices
            if index != movie_index
        ][:top_n]

        # Prepare recommendations
        recommendations = self.movies.iloc[
            similar_indices
        ].copy()

        recommendations["similarity_score"] = (
            similarity_scores[similar_indices]
        )

        # Return final recommendations
        return recommendations[
            [
                "movieId",
                "title",
                "genres",
                "similarity_score"
            ]
        ]


if __name__ == "__main__":

    recommender = MovieRecommender()

    movie_name = input("\nEnter a movie name: ")

    results = recommender.recommend_movies(
        movie_name,
        top_n=10
    )

    print("\n========== RECOMMENDED MOVIES ==========")

    if not results.empty:
        print(results.to_string(index=False))
    else:
        print("No recommendations available.")
