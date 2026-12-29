
import { useEffect, useState } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";

import MovieCard from "./MovieCard";
import { getMoviesByGenre } from "../services/api";

import "./DiscoverSection.css";

const GENRES = [
  "Action",
  "Adventure",
  "Animation",
  "Comedy",
  "Crime",
  "Documentary",
  "Drama",
  "Fantasy",
  "Horror",
  "Mystery",
  "Romance",
  "Sci-Fi",
  "Thriller",
];

function DiscoverSection({
  onRecommend,
  onQuickView,
  onViewDetails,
  loading,
}) {
  const [genreMovies, setGenreMovies] = useState({});
  const [loadingGenres, setLoadingGenres] = useState(true);

  useEffect(() => {
    let cancelled = false;

    const fetchGenreMovies = async () => {
      setLoadingGenres(true);

      try {
        const results = await Promise.all(
          GENRES.map(async (genre) => {
            try {
              const data = await getMoviesByGenre(genre, 20);
              return [genre, data.movies || []];
            } catch (error) {
              console.error(`Error loading ${genre}:`, error);
              return [genre, []];
            }
          })
        );

        if (!cancelled) {
          setGenreMovies(Object.fromEntries(results));
        }
      } finally {
        if (!cancelled) {
          setLoadingGenres(false);
        }
      }
    };

    fetchGenreMovies();

    return () => {
      cancelled = true;
    };
  }, []);

  const scrollRow = (genre, direction) => {
    const row = document.getElementById(
      `genre-row-${genre.replace(/\s+/g, "-")}`
    );

    if (row) {
      row.scrollBy({
        left: direction * 700,
        behavior: "smooth",
      });
    }
  };

  return (
    <section className="discover-section" id="discover">
      <div className="discover-heading">
        <h2>Explore by Genre</h2>
        <p>Discover movies from your favourite categories.</p>
      </div>

      {loadingGenres && (
        <p className="genre-loading">Loading movies by genre...</p>
      )}

      {GENRES.map((genre) => {
        const movies = genreMovies[genre] || [];

        if (!movies.length) return null;

        return (
          <div className="genre-section" key={genre}>
            <div className="genre-heading">
              <h3>{genre} Movies</h3>

              <div className="genre-arrows">
                <button
                  onClick={() => scrollRow(genre, -1)}
                  aria-label={`Previous ${genre} movies`}
                >
                  <ChevronLeft />
                </button>

                <button
                  onClick={() => scrollRow(genre, 1)}
                  aria-label={`Next ${genre} movies`}
                >
                  <ChevronRight />
                </button>
              </div>
            </div>

            <div
              className="genre-movie-row"
              id={`genre-row-${genre.replace(/\s+/g, "-")}`}
            >
              {movies.map((movie) => (
                <div className="genre-movie-card" key={movie.movieId}>
                  <MovieCard
                    movie={movie}
                    onRecommend={onRecommend}
                    onQuickView={onQuickView}
                    onViewDetails={onViewDetails}
                    loading={loading}
                  />
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </section>
  );
}

export default DiscoverSection;
