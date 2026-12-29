
import asyncio
import os
import re
import time
from pathlib import Path

import httpx
from dotenv import load_dotenv


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

WATCHMODE_API_KEY = os.getenv("WATCHMODE_API_KEY")

BASE_URL = "https://api.watchmode.com/v1"


# --------------------------------------------------
# WATCHMODE SERVICE
# --------------------------------------------------

class WatchmodeService:

    def __init__(self):
        self.api_key = WATCHMODE_API_KEY

        self.timeout = 20.0
        self.search_cache = {}
        self.details_cache = {}
        self.sources_cache = {}

    # --------------------------------------------------
    # COMMON API REQUEST
    # --------------------------------------------------

    async def _request(self, endpoint, params=None):
        if not self.api_key:
            raise RuntimeError(
                "WATCHMODE_API_KEY is missing from ml-service/.env"
            )

        url = f"{BASE_URL}{endpoint}"
        request_params = dict(params or {})
        request_params["apiKey"] = self.api_key

        try:
            async with httpx.AsyncClient(
                timeout=self.timeout
            ) as client:

                response = await client.get(
                    url,
                    params=request_params
                )

                if response.status_code == 401:
                    raise RuntimeError(
                        "Watchmode API key is invalid or unauthorized."
                    )

                if response.status_code == 403:
                    raise RuntimeError(
                        "Watchmode access is not available for this request."
                    )

                if response.status_code == 429:
                    raise RuntimeError(
                        "Watchmode API request limit exceeded."
                    )

                response.raise_for_status()

                return response.json()

        except httpx.TimeoutException:
            raise RuntimeError(
                "Watchmode API request timed out."
            )

        except httpx.HTTPStatusError as error:
            raise RuntimeError(
                f"Watchmode API error: HTTP {error.response.status_code}"
            )

        except httpx.RequestError:
            raise RuntimeError(
                "Could not connect to Watchmode API."
            )

    # --------------------------------------------------
    # GENERATE ALTERNATIVE SEARCH TITLES
    # --------------------------------------------------

    def _generate_search_titles(self, title):

        original_title = title.strip()

        search_titles = [original_title]

        # Remove alternative-language titles.
        # Example:
        # Seven Samurai (Shichinin no samurai)
        simplified_title = re.sub(
            r"\s*\([^()]*\)\s*$",
            "",
            original_title
        ).strip()

        if simplified_title and simplified_title not in search_titles:
            search_titles.append(simplified_title)

        # Move trailing articles to the beginning.
        # Example:
        # Shawshank Redemption, The
        # becomes:
        # The Shawshank Redemption

        article_match = re.match(
            r"^(.+),\s*(The|A|An)$",
            simplified_title,
            re.IGNORECASE
        )

        if article_match:

            article_title = (
                f"{article_match.group(2)} "
                f"{article_match.group(1)}"
            )

            if article_title not in search_titles:
                search_titles.append(article_title)

        return search_titles

    # --------------------------------------------------
    # SEARCH MOVIE
    # --------------------------------------------------

    async def search_movie(self, title, year=None):

        if not title or not title.strip():
            return None

        cache_key = (title.strip().casefold(), year)
        if cache_key in self.search_cache:
            return self.search_cache[cache_key]

        search_titles = self._generate_search_titles(title)

        for search_title in search_titles:

            params = {
                "search_field": "name",
                "search_value": search_title,
                "types": "movie,tv_series,tv_miniseries"
            }

            data = await self._request(
                "/search/",
                params=params
            )

            results = data.get("title_results", [])

            if not results:
                continue

            # Exact title matching
            exact_matches = [
                movie for movie in results
                if movie.get("name", "").strip().casefold()
                == search_title.casefold()
            ]

            # Verify release year
            if year:

                exact_matches = [
                    movie for movie in exact_matches
                    if str(movie.get("year", "")) == str(year)
                ]

            if exact_matches:
                self.search_cache[cache_key] = exact_matches[0]
                return self.search_cache[cache_key]

        self.search_cache[cache_key] = None
        return None

    # --------------------------------------------------
    # GET MOVIE DETAILS
    # --------------------------------------------------

    async def get_movie_details(self, watchmode_id):

        if not watchmode_id:
            return None

        if watchmode_id not in self.details_cache:
            self.details_cache[watchmode_id] = await self._request(
                f"/title/{watchmode_id}/details/"
            )

        return self.details_cache[watchmode_id]

    # --------------------------------------------------
    # GET STREAMING SOURCES
    # --------------------------------------------------

    async def get_streaming_sources(
        self,
        watchmode_id,
        region="IN"
    ):

        if not watchmode_id:
            return []

        cache_key = (watchmode_id, region.upper() if region else "")
        cached_sources = self.sources_cache.get(cache_key)
        if cached_sources and time.monotonic() - cached_sources[0] < 1800:
            return cached_sources[1]

        params = {}

        if region:
            params["regions"] = region.upper()

        data = await self._request(
            f"/title/{watchmode_id}/sources/",
            params=params
        )

        sources = data if isinstance(data, list) else []
        self.sources_cache[cache_key] = (time.monotonic(), sources)
        return sources

    # --------------------------------------------------
    # COMPLETE MOVIE INFORMATION
    # --------------------------------------------------

    async def get_movie_information(
        self,
        title,
        year=None,
        region="IN",
        include_sources=True
    ):

        movie = await self.search_movie(
            title,
            year
        )

        if not movie:

            return {
                "found": False,
                "message": "Movie not found in Watchmode."
            }

        watchmode_id = movie.get("id")

        if include_sources:
            details, sources = await asyncio.gather(
                self.get_movie_details(watchmode_id),
                self.get_streaming_sources(watchmode_id, region)
            )
        else:
            details = await self.get_movie_details(watchmode_id)
            sources = []

        return {
            "found": True,
            "watchmode_id": watchmode_id,
            "search_result": movie,
            "details": details,
            "streaming_sources": sources
        }


# --------------------------------------------------
# CREATE SERVICE INSTANCE
# --------------------------------------------------

watchmode_service = WatchmodeService()
