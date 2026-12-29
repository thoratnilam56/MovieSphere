
import { Film, Home, Compass, Search } from "lucide-react";

function Navbar({ value, onChange, onSearch, loading }) {
  const handleSubmit = (event) => {
    event.preventDefault();
    onSearch();
  };

  return (
    <nav className="navbar">
      <div className="brand">
        <Film size={28} />
        <span>
          Movie<span className="brand-highlight">Sphere</span>
        </span>
      </div>

      <div className="nav-links">
        <a href="#home">
          <Home size={17} /> Home
        </a>

        <a href="#discover">
          <Compass size={17} /> Discover
        </a>
      </div>

      <form className="navbar-search" onSubmit={handleSubmit}>
        <Search size={18} />

        <input
          type="text"
          placeholder="Search your favourite movie..."
          value={value}
          onChange={(event) => onChange(event.target.value)}
        />

        <button type="submit" disabled={loading || !value.trim()}>
          {loading ? "Searching..." : "Search"}
        </button>
      </form>
    </nav>
  );
}

export default Navbar;
