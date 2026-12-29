
import { useEffect, useRef, useState } from "react";

import {
  ChevronLeft,
  ChevronRight,
  Star,
  TrendingUp,
  Play,
} from "lucide-react";

import {
  getPopularMovies,
  getWatchmodeMovie,
} from "../services/api";

import "./HeroSlider.css";

function HeroSlider({ onMovieSelect }) {
  const [movies, setMovies] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [posters, setPosters] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Track requested posters without causing re-renders
  const requestedPosters = useRef(new Set());

  // Fetch popular movies
  useEffect(() => {
    let active = true;

    const fetchPopularMovies = async () => {
      try {
        setLoading(true);

        const data = await getPopularMovies(10);

        if (active) {
          setMovies(data.movies || []);
        }
      } catch (err) {
        console.error("Popular movies error:", err);

        if (active) {
          setError("Unable to load trending movies.");
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    fetchPopularMovies();

    return () => {
      active = false;
    };
  }, []);

  const movie = movies[currentIndex];

  // Fetch poster for currently displayed movie
  useEffect(() => {
    if (!movie?.title) return;

    const movieId = movie.movieId;

    // Avoid duplicate requests
    if (requestedPosters.current.has(movieId)) return;

    requestedPosters.current.add(movieId);

    let cancelled = false;

    const fetchPoster = async () => {
      try {
        const data = await getWatchmodeMovie(
          movie.title,
          null,
          "IN",
          { includeSources: false }
        );

        if (cancelled) return;

        const poster = data?.details?.poster || null;

        setPosters((previous) => ({
          ...previous,
          [movieId]: poster,
        }));
      } catch (err) {
        console.error(
          `Poster fetch failed for ${movie.title}:`,
          err
        );

        if (!cancelled) {
          setPosters((previous) => ({
            ...previous,
            [movieId]: null,
          }));
        }
      }
    };

    fetchPoster();

    return () => {
      cancelled = true;
    };
  }, [movie?.movieId, movie?.title]);

  // Automatic slider
  useEffect(() => {
    if (movies.length <= 1) return;

    const interval = setInterval(() => {
      setCurrentIndex((previous) =>
        (previous + 1) % movies.length
      );
    }, 5000);

    return () => clearInterval(interval);
  }, [movies.length]);

  const previousSlide = () => {
    setCurrentIndex((previous) =>
      (previous - 1 + movies.length) % movies.length
    );
  };

  const nextSlide = () => {
    setCurrentIndex((previous) =>
      (previous + 1) % movies.length
    );
  };

  if (loading) {
    return (
      <section className="hero-slider hero-slider-message">
        <p>Loading trending movies...</p>
      </section>
    );
  }

  if (error || !movies.length) {
    return (
      <section className="hero-slider hero-slider-message">
        <p>{error || "No trending movies available."}</p>
      </section>
    );
  }

  const poster = posters[movie.movieId];

  return (
    <section className="hero-slider" id="home">
      <div className="hero-slide">

        {poster && (
          <img
            className="hero-background"
            src={poster}
            alt=""
          />
        )}

        <div className="hero-overlay"></div>

        <div className="hero-content">

          <span className="trending-label">
            <TrendingUp size={17} />
            Trending on MovieSphere
          </span>

          <h1>{movie.title}</h1>

          <p className="hero-genres">
            {movie.genres?.replaceAll("|", " • ")}
          </p>

          <div className="hero-rating">

            <span>
              <Star size={17} fill="currentColor" />
              {Number(movie.average_rating).toFixed(1)}/5
            </span>

            <span>
              {Number(movie.rating_count).toLocaleString("en-IN")}
              {" "}ratings
            </span>

          </div>

          <button
            className="hero-details-btn"
            onClick={() => onMovieSelect?.(movie)}
          >
            <Play size={18} fill="currentColor" />
            View Details
          </button>

        </div>

        {poster && (
          <div className="hero-poster-container">
            <img
              className="hero-poster"
              src={poster}
              alt={`${movie.title} poster`}
            />
          </div>
        )}

        <button
          className="hero-arrow hero-prev"
          onClick={previousSlide}
          aria-label="Previous movie"
        >
          <ChevronLeft />
        </button>

        <button
          className="hero-arrow hero-next"
          onClick={nextSlide}
          aria-label="Next movie"
        >
          <ChevronRight />
        </button>

        <div className="hero-dots">
          {movies.map((item, index) => (
            <button
              key={item.movieId}
              className={
                index === currentIndex ? "active" : ""
              }
              onClick={() => setCurrentIndex(index)}
              aria-label={`Show movie ${index + 1}`}
            />
          ))}
        </div>

      </div>
    </section>
  );
}

export default HeroSlider;
