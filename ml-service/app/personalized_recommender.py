
import pandas as pd
import numpy as np

from sklearn.metrics.pairwise import cosine_similarity

from app.vectorizer import create_movie_vectors


RATINGS_PATH = "ml-latest/ratings.csv"


class PersonalizedRecommender:

    def __init__(self):

        # Load movie data and TF-IDF vectors
        self.movies, self.movie_vectors, self.tfidf = (
            create_movie_vectors()
        )

        # Map movie IDs to vector positions
        self.movie_indices = pd.Series(
            self.movies.index,
            index=self.movies["movieId"]
        ).to_dict()

    def get_user_ratings(self, user_id):

        user_ratings = []

        # Read ratings in chunks to save memory
        for chunk in pd.read_csv(
            RATINGS_PATH,
            chunksize=1_000_000
        ):

            user_data = chunk[
                chunk["userId"] == user_id
            ]

            if not user_data.empty:
                user_ratings.append(user_data)

        if not user_ratings:
            return pd.DataFrame()

        return pd.concat(
            user_ratings,
            ignore_index=True
        )

    def recommend_for_user(
        self,
        user_id,
        top_n=10,
        min_rating=4.0
    ):

        # Get user's rating history
        ratings = self.get_user_ratings(user_id)

        if ratings.empty:
            print("No rating history found for this user.")
            return pd.DataFrame()

        print("\nTotal movies rated:", len(ratings))

        # Find movies liked by the user
        liked_movies = ratings[
            ratings["rating"] >= min_rating
        ]

        if liked_movies.empty:
            print("No highly rated movies found.")
            return pd.DataFrame()

        print("Highly rated movies:", len(liked_movies))

        # Get vector positions of liked movies
        liked_indices = [
            self.movie_indices[movie_id]
            for movie_id in liked_movies["movieId"].unique()
            if movie_id in self.movie_indices
        ]

        if not liked_indices:
            print("No matching movies found.")
            return pd.DataFrame()

        # Build user preference profile
        user_profile = np.asarray(
            self.movie_vectors[liked_indices].mean(axis=0)
        )

        # Calculate similarity with all movies
        similarity_scores = cosine_similarity(
            user_profile,
            self.movie_vectors
        ).flatten()

        # Exclude already-rated movies
        rated_indices = {
            self.movie_indices[movie_id]
            for movie_id in ratings["movieId"].unique()
            if movie_id in self.movie_indices
        }

        # Rank movies by similarity
        sorted_indices = similarity_scores.argsort()[::-1]

        recommended_indices = [
            index
            for index in sorted_indices
            if index not in rated_indices
        ][:top_n]

        if not recommended_indices:
            print("No recommendations available.")
            return pd.DataFrame()

        # Prepare recommendations
        recommendations = self.movies.iloc[
            recommended_indices
        ].copy()

        recommendations["similarity_score"] = (
            similarity_scores[recommended_indices]
        )

        return recommendations[
            [
                "movieId",
                "title",
                "genres",
                "similarity_score"
            ]
        ]


if __name__ == "__main__":

    recommender = PersonalizedRecommender()

    user_id = int(input("\nEnter User ID: "))

    results = recommender.recommend_for_user(
        user_id=user_id,
        top_n=10,
        min_rating=4.0
    )

    print("\n========== PERSONALIZED RECOMMENDATIONS ==========")

    if not results.empty:
        print(results.to_string(index=False))
    else:
        print("No recommendations found.")
