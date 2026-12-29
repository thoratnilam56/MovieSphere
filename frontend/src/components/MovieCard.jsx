
import { useEffect, useRef, useState } from "react";
import { Eye, Info, Sparkles } from "lucide-react";
import { getWatchmodeMovie } from "../services/api";

function MovieCard({
  movie,
  onRecommend,
  onQuickView,
  onViewDetails,
  showRecommend = true,
  loading = false,
}) {
  const [posterResult, setPosterResult] = useState(null);
  const [posterLoadingTitle, setPosterLoadingTitle] = useState("");
  const posterRef = useRef(null);

  const title = movie?.title?.trim() || "";

  useEffect(() => {
    if (!title) return;

    let active = true;

    const fetchPoster = () => {
      setPosterLoadingTitle(title);

      getWatchmodeMovie(
        title,
        null,
        "IN",
        { includeSources: false }
      ).then((data) => {
        if (!active) return;

        setPosterResult({
          title,
          poster: data?.details?.poster || null,
        });
      }).catch((error) => {
        console.error(`Poster fetch failed for ${title}:`, error);

        if (active) {
          setPosterResult({ title, poster: null });
        }
      }).finally(() => {
        if (active) {
          setPosterLoadingTitle((currentTitle) =>
            currentTitle === title ? "" : currentTitle
          );
        }
      });
    };

    const element = posterRef.current;
    if (!element || typeof IntersectionObserver === "undefined") {
      fetchPoster();
    } else {
      const observer = new IntersectionObserver(
        ([entry]) => {
          if (entry.isIntersecting) {
            observer.disconnect();
            fetchPoster();
          }
        },
        { rootMargin: "250px" }
      );
      observer.observe(element);

      return () => {
        active = false;
        observer.disconnect();
      };
    }

    return () => {
      active = false;
    };
  }, [title]);

  const resultMatches = posterResult?.title === title;
  const poster = resultMatches ? posterResult.poster : null;
  const imageLoading = posterLoadingTitle === title;

  const handleRecommend = () => {
    if (!title || loading) return;

    if (typeof onRecommend === "function") {
      onRecommend(title);
    }
  };

  return (
    <div className="movie-card">
      <div className="movie-poster" ref={posterRef}>
        {poster ? (
          <img
            src={poster}
            alt={`${title} poster`}
            onError={() => {
              setPosterResult({ title, poster: null });
            }}
          />
        ) : (
          <div className="poster-placeholder">
            {imageLoading
              ? "Loading poster..."
              : resultMatches
                ? "Poster unavailable"
                : "Poster loads when visible"}
          </div>
        )}
      </div>

      <div className="movie-info">
        <h3>{title}</h3>
        <p>{movie.genres || "Genre unavailable"}</p>

        {movie.similarity_score !== undefined && (
          <span className="similarity">
            Similarity:{" "}
            {(movie.similarity_score * 100).toFixed(1)}%
          </span>
        )}

        <div className="movie-actions">
          <button
            type="button"
            className="quick-view-btn"
            onClick={() => onQuickView?.(title)}
          >
            <Eye size={16} />
            Quick View
          </button>

          <button
            type="button"
            className="details-btn"
            onClick={() => onViewDetails?.(title)}
          >
            <Info size={16} />
            Full Details
          </button>
        </div>

        {showRecommend && (
          <button
            type="button"
            className="recommend-btn"
            onClick={handleRecommend}
            disabled={loading}
          >
            <Sparkles size={16} />
            {loading
              ? "Finding Similar Movies..."
              : "Find Similar Movies"}
          </button>
        )}
      </div>
    </div>
  );
}

export default MovieCard;
