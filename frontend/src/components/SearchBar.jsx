import { Search } from "lucide-react";

function SearchBar({ value, onChange, onSearch, loading }) {
  const handleSubmit = (event) => {
    event.preventDefault();
    onSearch();
  };

  return (
    <form className="search-bar" onSubmit={handleSubmit}>
      <Search size={21} />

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
  );
}

export default SearchBar;