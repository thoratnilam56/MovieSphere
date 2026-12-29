import MovieDetails from "./MovieDetails.jsx";
import { ArrowLeft } from "lucide-react";

function MovieDetailsPage({ movieTitle, onBack }) {
  return (
    <div className="movie-details-page">
      <button
        className="back-to-home-btn"
        onClick={onBack}
      >
        <ArrowLeft size={18} />
        Back to Movies
      </button>

      <MovieDetails
        movieTitle={movieTitle}
        fullPage={true}
      />
    </div>
  );
}

export default MovieDetailsPage;
