import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000",
  timeout: 30000,
});

const watchmodeRequests = new Map();

export const searchMovies = async (title) => {
  const response = await api.get("/movies/search", {
    params: { title },
  });

  return response.data;
};

export const getMovieRecommendations = async (title, topN = 10) => {
  try {
    const response = await api.get("/recommendations/movie", {
      params: {
        title: title.trim(),
        top_n: topN,
      },
    });

    return response.data;
  } catch (error) {
    console.error("Recommendation API Error:", error.response?.data || error.message);
    throw error;
  }
};

// Get popular movies for Hero Slider
export const getPopularMovies = async (limit = 10) => {
  const response = await api.get("/movies/popular", {
    params: { limit },
  });

  return response.data;
};

export const getUserRecommendations = async (userId, topN = 10) => {
  const response = await api.get(`/recommendations/user/${userId}`, {
    params: { top_n: topN },
  });

  return response.data;
};

export const getMoviesByGenre = async (genre, limit = 20) => {
  const response = await api.get(
    `/movies/genre/${encodeURIComponent(genre)}`,
    {
      params: { limit },
    }
  );

  return response.data;
};


export const getWatchmodeMovie = async (
  originalTitle,
  year = null,
  region = "IN",
  { includeSources = true } = {}
) => {
  let title = originalTitle?.trim() || "";

  // Extract release year
  const yearMatch = title.match(/\((\d{4})\)\s*$/);

  if (yearMatch && !year) {
    year = Number(yearMatch[1]);
  }

  // Remove release year
  if (yearMatch) {
    title = title.replace(/\s*\(\d{4}\)\s*$/, "").trim();
  }

  // Remove alternative-language titles
  // Example: Seven Samurai (Shichinin no samurai)
  title = title.replace(/\s*\([^()]*\)\s*$/, "").trim();

  // Move trailing articles to the beginning
  // Example: Shawshank Redemption, The -> The Shawshank Redemption
  const articleMatch = title.match(/^(.+),\s*(The|A|An)$/i);

  if (articleMatch) {
    title = `${articleMatch[2]} ${articleMatch[1]}`;
  }

  const cacheKey = JSON.stringify([
    title.toLocaleLowerCase(),
    year,
    region,
    includeSources
  ]);
  const cachedRequest = watchmodeRequests.get(cacheKey);
  if (cachedRequest) return cachedRequest;

  const request = api.get("/movies/watchmode", {
    params: {
      title,
      ...(year ? { year } : {}),
      region,
      include_sources: includeSources
    }
  }).then((response) => response.data);

  watchmodeRequests.set(cacheKey, request);
  request.catch(() => {
    if (watchmodeRequests.get(cacheKey) === request) {
      watchmodeRequests.delete(cacheKey);
    }
  });

  return request;
};



export default api;