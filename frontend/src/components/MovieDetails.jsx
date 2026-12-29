
import { useEffect, useState } from "react";
import { getWatchmodeMovie } from "../services/api";

import {
  Star,
  Clock,
  Calendar,
  Globe,
  Award,
  LoaderCircle,
  ExternalLink,
  PlayCircle,
} from "lucide-react";

function getSafeTrailerUrl(value) {
  if (typeof value !== "string") return null;

  try {
    const url = new URL(value);
    return url.protocol === "https:" ? url : null;
  } catch {
    return null;
  }
}

function getYouTubeEmbedUrl(value) {
  const url = getSafeTrailerUrl(value);
  if (!url) return null;

  let videoId = "";
  if (url.hostname === "youtu.be") {
    videoId = url.pathname.slice(1);
  } else if (
    ["youtube.com", "www.youtube.com", "m.youtube.com"].includes(url.hostname)
  ) {
    if (url.pathname === "/watch") {
      videoId = url.searchParams.get("v") || "";
    } else if (url.pathname.startsWith("/embed/")) {
      videoId = url.pathname.split("/")[2] || "";
    }
  }

  return /^[\w-]{11}$/.test(videoId)
    ? `https://www.youtube-nocookie.com/embed/${videoId}?rel=0`
    : null;
}

function MovieDetails({ movieTitle, onClose, fullPage = false }) {
  const [movie, setMovie] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!movieTitle?.trim()) return;

    let active = true;

    const fetchDetails = async () => {
      setLoading(true);
      setMovie(null);
      setError("");

      try {
        const data = await getWatchmodeMovie(movieTitle);

        if (!active) return;

        if (data?.found && data.details) {
          setMovie(data);
          setError("");
        } else {
          setMovie(null);
          setError("Movie details could not be found.");
        }
      } catch (err) {
        console.error("Watchmode movie details error:", err);

        if (active) {
          setMovie(null);
          setError(
            err.response?.data?.detail ||
            "Unable to fetch movie details."
          );
        }
      } finally {
        if (active) {
          setLoading(false);
        }
      }
    };

    fetchDetails();

    return () => {
      active = false;
    };
  }, [movieTitle]);

  if (!movieTitle?.trim()) {
    return (
      <div className="details-error">
        <p>No movie selected.</p>
        {onClose && <button onClick={onClose}>Close</button>}
      </div>
    );
  }

  if (loading) {
    return (
      <div className="details-loading">
        <LoaderCircle className="loading-icon" size={35} />
        <p>Loading movie details...</p>
      </div>
    );
  }

  if (error || !movie) {
    return (
      <div className="details-error">
        <p>{error || "Movie details unavailable."}</p>
        {onClose && (
          <button onClick={onClose}>Close</button>
        )}
      </div>
    );
  }

  const details = movie.details;
  const sources = movie.streaming_sources || [];

  const poster = details.poster;
  const title = details.title || movie.search_result?.name || movieTitle;

  const releaseYear =
    details.release_date?.substring(0, 4) ||
    details.year ||
    movie.search_result?.year ||
    "N/A";

  const runtime = details.runtime_minutes
    ? `${details.runtime_minutes} min`
    : "N/A";

  const rating = details.user_rating;

  const genres = details.genre_names || [];
  const trailerUrl = getSafeTrailerUrl(details.trailer);
  const trailerEmbedUrl = getYouTubeEmbedUrl(details.trailer);

  const uniqueSources = [
    ...new Map(
      sources.map((source) => [
        `${source.name}|${source.type}|${source.web_url || source.source_id}`,
        source,
      ])
    ).values(),
  ];

  const getSourceType = (type) => {
    const types = {
      sub: "Subscription",
      rent: "Rent",
      buy: "Buy",
      free: "Free",
      tv: "TV",
    };

    return types[type] || type || "Available";
  };

  return (
    <div className={`movie-details ${fullPage ? "full-page-details" : ""}`}>

      {onClose && (
        <button
          className="details-close-btn"
          onClick={onClose}
        >
          ✕
        </button>
      )}

      <div className="details-hero">

        {poster ? (
          <img
            className="details-poster"
            src={poster}
            alt={`${title} poster`}
          />
        ) : (
          <div className="details-poster poster-placeholder">
            Poster unavailable
          </div>
        )}

        <div className="details-content">

          <h1>{title}</h1>

          <div className="details-meta">

            <span>
              <Calendar size={15} />
              {releaseYear}
            </span>

            <span>
              <Clock size={15} />
              {runtime}
            </span>

            <span>
              {details.us_rating || "Rating unavailable"}
            </span>

          </div>

          {rating != null && (
            <div className="details-rating">
              <Star size={19} fill="currentColor" />
              <strong>{rating}</strong>
              <span>/ 10 Watchmode</span>
            </div>
          )}

          <p className="details-genre">
            {genres.length > 0
              ? genres.join(", ")
              : "Genre unavailable"}
          </p>

          <p className="details-plot">
            {details.plot_overview || "Plot unavailable."}
          </p>

          {movie.data_source === "MovieLens" && (
            <p className="details-plot">
              {movie.message}
            </p>
          )}

        </div>
      </div>

      <div className="details-information">

        <div>
          <Calendar size={18} />
          <strong>Release Date</strong>
          <p>{details.release_date || "N/A"}</p>
        </div>

        <div>
          <Clock size={18} />
          <strong>Runtime</strong>
          <p>{runtime}</p>
        </div>

        <div>
          <Globe size={18} />
          <strong>Language</strong>
          <p>{details.original_language || "N/A"}</p>
        </div>

        <div>
          <Award size={18} />
          <strong>Watchmode Rating</strong>
          <p>{rating != null ? `${rating}/10` : "N/A"}</p>
        </div>

      </div>

      <section className="trailer-section">
        <h2>
          <PlayCircle size={22} />
          Official Trailer
        </h2>

        {trailerEmbedUrl ? (
          <div className="trailer-frame">
            <iframe
              src={trailerEmbedUrl}
              title={`${title} official trailer`}
              loading="lazy"
              referrerPolicy="strict-origin-when-cross-origin"
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
              allowFullScreen
            />
          </div>
        ) : trailerUrl ? (
          <a
            className="trailer-link"
            href={trailerUrl.href}
            target="_blank"
            rel="noopener noreferrer"
          >
            Watch trailer
            <ExternalLink size={16} />
          </a>
        ) : (
          <p className="no-trailer">
            A trailer is not currently available for this title.
          </p>
        )}
      </section>

      <section className="streaming-section">

        <h2>
          <PlayCircle size={22} />
          Where to Watch in India
        </h2>

        {uniqueSources.length > 0 ? (

          <div className="streaming-list">

            {uniqueSources.map((source, index) => (

              <div
                className="streaming-card"
                key={`${source.name}-${source.type}-${index}`}
              >

                <div className="streaming-info">

                  <h3>{source.name || "OTT Platform"}</h3>

                  <span className="streaming-type">
                    {getSourceType(source.type)}
                  </span>
                  {source.format && (
                    <span className="streaming-format">
                      {source.format}
                    </span>
                  )}

                </div>

                {source.web_url && (

                  <a
                    href={source.web_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="watch-now-btn"
                  >
                    Watch Now
                    <ExternalLink size={15} />
                  </a>

                )}

              </div>

            ))}

          </div>

        ) : (

          <p className="no-streaming">
            Streaming availability is currently unavailable
            for this movie in India.
          </p>

        )}

      </section>

    </div>
  );
}

export default MovieDetails;
