
import { useEffect, useRef, useState } from "react";

import Navbar from "./components/Navbar";
import MovieCard from "./components/MovieCard";
import MovieQuickView from "./components/MovieQuickView";
import MovieDetailsPage from "./components/MovieDetailsPage";
import HeroSlider from "./components/HeroSlider";
import DiscoverSection from "./components/DiscoverSection";

import {
  searchMovies,
  getMovieRecommendations,
} from "./services/api";

import "./App.css";

function App() {
  const [search, setSearch] = useState("");
  const [movies, setMovies] = useState([]);
  const [recommendations, setRecommendations] = useState([]);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selectedMovie, setSelectedMovie] = useState("");

  const recommendationsRef = useRef(null);
  const searchResultsRef = useRef(null);

  const [quickViewMovie, setQuickViewMovie] = useState("");
  const [detailsPageMovie, setDetailsPageMovie] = useState("");

  useEffect(() => {
    if (recommendations.length > 0) {
      recommendationsRef.current?.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    }
  }, [recommendations]);

  useEffect(() => {
    if (movies.length > 0) {
      searchResultsRef.current?.scrollIntoView({
        behavior: "auto",
        block: "start",
      });
    }
  }, [movies]);

  // Search movies
  const handleSearch = async () => {
    if (!search.trim() || loading) return;

    setLoading(true);
    setError("");
    setMovies([]);
    setRecommendations([]);
    setSelectedMovie("");
    setQuickViewMovie("");
    setDetailsPageMovie("");

    try {
      const data = await searchMovies(search.trim());

      setMovies(data.movies || []);

      if (!data.movies?.length) {
        setError("No movies found.");
      }
    } catch (err) {
      console.error("Movie search error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to search movies."
      );
    } finally {
      setLoading(false);
    }
  };

  // Similar movie recommendations
  const handleRecommend = async (title) => {
    if (!title?.trim() || loading) return;

    setLoading(true);
    setError("");
    setRecommendations([]);
    setSelectedMovie(title);

    try {
      const data = await getMovieRecommendations(title.trim(), 10);

      if (data.status === "multiple_matches") {
        setError(
          "Multiple movies found. Please select an exact title."
        );

        setMovies(data.movies || []);
      } else if (data.status === "success") {
        setRecommendations(data.recommendations || []);

        if (!data.recommendations?.length) {
          setError("No similar movies found.");
        }
      } else {
        setError("Unexpected recommendation response.");
      }
    } catch (err) {
      console.error("Recommendation API error:", err);

      setError(
        err.response?.data?.detail ||
        "Unable to generate recommendations."
      );
    } finally {
      setLoading(false);
    }
  };

  // Quick View
  const handleQuickView = (title) => {
    setQuickViewMovie(title);
  };

  const closeQuickView = () => {
    setQuickViewMovie("");
  };

  // Full movie details
  const handleViewDetails = (title) => {
    setQuickViewMovie("");
    setDetailsPageMovie(title);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  const handleBackToMovies = () => {
    setDetailsPageMovie("");

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });
  };

  return (
    <div className="app">
      <Navbar
        value={search}
        onChange={setSearch}
        onSearch={handleSearch}
        loading={loading}
      />

      <main>
        {detailsPageMovie ? (
          <MovieDetailsPage
            movieTitle={detailsPageMovie}
            onBack={handleBackToMovies}
          />
        ) : (
          <>
            {/* Trending Movies */}
            <HeroSlider
              onMovieSelect={(movie) =>
                handleViewDetails(movie.title)
              }
            />

            {/* Genre-wise Discover Section */}
            <DiscoverSection
              onRecommend={handleRecommend}
              onQuickView={handleQuickView}
              onViewDetails={handleViewDetails}
              loading={loading}
            />

            {/* Error Message */}
            {error && (
              <div className="error-message">
                {error}
              </div>
            )}

            {/* Loading Message */}
            {loading && (
              <p className="loading-message">
                {recommendations.length === 0 && selectedMovie
                  ? `Finding movies similar to ${selectedMovie}...`
                  : "Loading movies..."}
              </p>
            )}

            {/* Search Results */}
            {movies.length > 0 && (
              <section
                className="content-section"
                ref={searchResultsRef}
              >
                <h2>Search Results</h2>

                <div className="movie-grid">
                  {movies.map((movie) => (
                    <MovieCard
                      key={movie.movieId}
                      movie={movie}
                      onRecommend={handleRecommend}
                      onQuickView={handleQuickView}
                      onViewDetails={handleViewDetails}
                      loading={loading}
                    />
                  ))}
                </div>
              </section>
            )}

            {/* Recommendations */}
            {recommendations.length > 0 && (
              <section
                className="content-section"
                ref={recommendationsRef}
              >
                <h2>
                  Movies Similar To{" "}
                  <span className="highlight">
                    {selectedMovie}
                  </span>
                </h2>

                <div className="movie-grid">
                  {recommendations.map((movie) => (
                    <MovieCard
                      key={movie.movieId}
                      movie={movie}
                      onRecommend={handleRecommend}
                      onQuickView={handleQuickView}
                      onViewDetails={handleViewDetails}
                      showRecommend={false}
                      loading={loading}
                    />
                  ))}
                </div>
              </section>
            )}

            {/* Empty State */}
            {!movies.length &&
              !recommendations.length &&
              !loading &&
              !error && (
                <section className="empty-section">
                  <span>🍿</span>
                  <h2>Ready for your next movie?</h2>
                  <p>
                    Search for a movie from the Navbar
                    to discover similar recommendations.
                  </p>
                </section>
              )}
          </>
        )}
      </main>

      <footer className="footer">
        <p>
          MovieSphere | AI-Powered OTT Recommendation System
        </p>
      </footer>

      {quickViewMovie && (
        <MovieQuickView
          movieTitle={quickViewMovie}
          onClose={closeQuickView}
        />
      )}
    </div>
  );
}

export default App;
