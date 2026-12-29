import os
import re

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from app.popular_movies import PopularMovies
from app.watchmode_service import watchmode_service
from app.recommender import MovieRecommender
from app.personalized_recommender import PersonalizedRecommender


def _normalize_catalog_title(title):
    normalized = str(title).strip()
    while True:
        simplified = re.sub(r"\s*\([^()]*\)\s*$", "", normalized).strip()
        if simplified == normalized:
            break
        normalized = simplified

    article_match = re.match(
        r"^(.+),\s*(The|A|An)$",
        normalized,
        re.IGNORECASE
    )
    if article_match:
        normalized = f"{article_match.group(2)} {article_match.group(1)}"

    return " ".join(normalized.casefold().split())


# Initialize FastAPI
app = FastAPI(
    title="OTT Movie Recommendation API",
    description="Machine Learning based movie recommendation system",
    version="1.0.0"
)


# Allow React frontend communication
frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Initialize recommendation engines once
movie_recommender = MovieRecommender()
normalized_movie_titles = movie_recommender.movies["clean_title"].map(
    _normalize_catalog_title
)
personalized_recommender = PersonalizedRecommender()

# Initialize popular movies service
popular_movies_service = PopularMovies(
    movies=movie_recommender.movies
)


# Health check API
@app.get("/")
def home():
    return {
        "message": "OTT Movie Recommendation API is running",
        "status": "success"
    }


# Search movies API
@app.get("/movies/search")
def search_movies(
    title: str = Query(..., min_length=1)
):
    movies = movie_recommender.movies
    search_title = title.strip()
    normalized_search_title = _normalize_catalog_title(search_title)
    if not normalized_search_title:
        return {"status": "success", "total": 0, "movies": []}

    search_variants = {normalized_search_title}
    if not re.match(r"^(the|a|an)\s", normalized_search_title):
        search_variants.update(
            f"{article} {normalized_search_title}"
            for article in ("the", "a", "an")
        )

    clean_titles = movies["clean_title"].str.casefold()
    full_titles = movies["title"].str.casefold()

    exact_matches = movies[
        (clean_titles == search_title.casefold()) |
        (full_titles == search_title.casefold()) |
        normalized_movie_titles.isin(search_variants)
    ]
    prefix_matches = movies[
        normalized_movie_titles.str.startswith(
            tuple(search_variants),
            na=False
        ) &
        ~movies["movieId"].isin(exact_matches["movieId"])
    ]
    partial_matches = movies[
        (
            clean_titles.str.contains(
                search_title,
                case=False,
                regex=False,
                na=False
            ) |
            normalized_movie_titles.str.contains(
                normalized_search_title,
                regex=False,
                na=False
            )
        ) &
        ~movies["movieId"].isin(exact_matches["movieId"]) &
        ~movies["movieId"].isin(prefix_matches["movieId"])
    ]

    matched_movies = pd.concat(
        [exact_matches, prefix_matches, partial_matches]
    ).head(20)

    return {
        "status": "success",
        "total": len(matched_movies),
        "movies": matched_movies[
            ["movieId", "title", "genres"]
        ].to_dict(orient="records")
    }


def _catalog_movie_information(title, year=None):
    search_title = title.strip()
    year_match = re.search(r"\((\d{4})\)\s*$", search_title)
    if year_match:
        year = year or int(year_match.group(1))
        search_title = search_title[:year_match.start()].strip()

    movies = movie_recommender.movies
    normalized_search_title = _normalize_catalog_title(search_title)
    matches = movies[
        normalized_movie_titles == normalized_search_title
    ]
    if year is not None:
        matches = matches[matches["year"] == year]

    if matches.empty:
        return None

    row = matches.iloc[0]
    movie_year = int(row["year"]) if pd.notna(row["year"]) else None
    genres = [
        genre for genre in str(row["genres"]).split("|")
        if genre and genre != "(no genres listed)"
    ]
    display_title = row["clean_title"]

    return {
        "found": True,
        "data_source": "MovieLens",
        "message": (
            "Showing catalog details; poster, synopsis, and streaming "
            "availability are not available from the local dataset."
        ),
        "watchmode_id": None,
        "search_result": {
            "id": int(row["movieId"]),
            "name": display_title,
            "year": movie_year
        },
        "details": {
            "title": display_title,
            "year": movie_year,
            "release_date": None,
            "runtime_minutes": None,
            "user_rating": None,
            "genre_names": genres,
            "poster": None,
            "plot_overview": None,
            "original_language": None,
            "us_rating": None
        },
        "streaming_sources": []
    }


@app.get("/movies/popular")
def get_popular_movies(
    limit: int = Query(default=10, ge=1, le=50)
):

    try:
        result = popular_movies_service.get_popular_movies(
            limit=limit
        )

        if result.empty:
            raise HTTPException(
                status_code=404,
                detail="No popular movies found"
            )

        return {
            "status": "success",
            "total": len(result),
            "movies": result.to_dict(
                orient="records"
            )
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

# Similar movies API
@app.get("/recommendations/movie")
def recommend_movies(
    title: str = Query(..., min_length=1),
    top_n: int = Query(default=10, ge=1, le=50)
):

    movies = movie_recommender.movies

    search_title = title.strip().casefold()
    exact_matches = movies[
        movies["title"].str.casefold() == search_title
    ]

    if exact_matches.empty:
        exact_matches = movies[
            movies["clean_title"].str.casefold() == search_title
        ]

    if exact_matches.empty:
        partial_matches = movies[
            movies["title"].str.contains(
                title.strip(),
                case=False,
                regex=False,
                na=False
            )
        ]

        if partial_matches.empty:
            raise HTTPException(
                status_code=404,
                detail="Movie not found. Search for a movie first."
            )

        if len(partial_matches) > 1:
            return {
                "status": "multiple_matches",
                "message": "Please select an exact movie title.",
                "movies": partial_matches[
                    ["movieId", "title"]
                ].head(20).to_dict(orient="records")
            }

    elif len(exact_matches) > 1:
        return {
            "status": "multiple_matches",
            "message": "Multiple movies have this title.",
            "movies": exact_matches[
                ["movieId", "title"]
            ].to_dict(orient="records")
        }

    result = movie_recommender.recommend_movies(
        exact_matches.iloc[0]["title"],
        top_n=top_n
    )

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="No recommendations available"
        )

    return {
        "status": "success",
        "input_movie": title,
        "total": len(result),
        "recommendations": result.to_dict(
            orient="records"
        )
    }


# Personalized recommendations API
@app.get("/recommendations/user/{user_id}")
def recommend_for_user(
    user_id: int,
    top_n: int = Query(default=10, ge=1, le=50)
):

    result = personalized_recommender.recommend_for_user(
        user_id=user_id,
        top_n=top_n,
        min_rating=4.0
    )

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="No personalized recommendations found"
        )

    return {
        "status": "success",
        "user_id": user_id,
        "total": len(result),
        "recommendations": result.to_dict(
            orient="records"
        )
    }


@app.get("/movies/genre/{genre}")
def get_movies_by_genre(
    genre: str,
    limit: int = Query(default=20, ge=1, le=50)
):
    try:
        result = popular_movies_service.get_movies_by_genre(
            genre=genre,
            limit=limit
        )

        if result.empty:
            raise HTTPException(
                status_code=404,
                detail=f"No popular movies found for genre: {genre}"
            )

        return {
            "status": "success",
            "genre": genre,
            "total": len(result),
            "movies": result.to_dict(orient="records")
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

@app.get("/movies/watchmode")
async def get_watchmode_movie(
    title: str = Query(..., min_length=1),
    year: int = Query(None),
    region: str = Query("IN", min_length=2, max_length=2),
    include_sources: bool = Query(default=True)
):
    try:
        result = await watchmode_service.get_movie_information(
            title=title,
            year=year,
            region=region,
            include_sources=include_sources
        )
    except RuntimeError as error:
        result = None
        watchmode_error = str(error)
    else:
        watchmode_error = None

    if result and result.get("found"):
        return result

    catalog_result = _catalog_movie_information(title, year)
    if catalog_result:
        if watchmode_error:
            catalog_result["message"] = (
                f"{catalog_result['message']} Watchmode issue: "
                f"{watchmode_error}"
            )
        return catalog_result

    if watchmode_error:
        raise HTTPException(status_code=502, detail=watchmode_error)

    raise HTTPException(
        status_code=404,
        detail="Movie not found in Watchmode or the local movie catalog."
    )