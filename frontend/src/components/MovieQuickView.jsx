
import MovieDetails from "./MovieDetails";

function MovieQuickView({ movieTitle, onClose }) {
  const handleOverlayClick = (event) => {
    if (event.target === event.currentTarget) {
      onClose();
    }
  };

  return (
    <div
      className="quick-view-overlay"
      onClick={handleOverlayClick}
    >
      <div
        className="quick-view-modal"
        role="dialog"
        aria-modal="true"
        aria-label={`Quick view: ${movieTitle}`}
      >
        <MovieDetails
          movieTitle={movieTitle}
          onClose={onClose}
        />
      </div>
    </div>
  );
}

export default MovieQuickView;
