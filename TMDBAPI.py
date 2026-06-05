# TMDBAPI.py
import aiohttp
from typing import Dict, Optional

import config as con


class TMDBService:
    def __init__(self):
        self.api_key = con.TMDB_API_KEY
        self.base_url = con.TMDB_BASE_URL

    async def _search_movie(self, query: str, lang: str = "ru-RU") -> Optional[Dict]:
        """Приватный метод: поиск фильма"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/search/movie"
            params = {
                "api_key": self.api_key,
                "query": query,
                "language": "ru-RU",
                "page": 1
            }
            
            async with session.get(url, params=params) as resp:
                if resp.status != 200:
                    return None
                data = await resp.json()
                return data.get("results")

    async def _get_movie_details(self, movie_id: int, lang: str = "ru-RU") -> Optional[Dict]:
        """Приватный метод: получение полной информации"""
        async with aiohttp.ClientSession() as session:
            url = f"{self.base_url}/movie/{movie_id}"
            params = {
                "api_key": self.api_key,
                "language": "ru-RU",
                "append_to_response": "videos"  #трейлер
            }
            
            async with session.get(url, params=params) as resp:
                if resp.status != 200:
                    return None
                return await resp.json()

    async def find_movie(self, query: str) -> Optional[Dict]:
        """
        Главный метод: 
        1. Ищет фильм
        2. Берёт первый результат
        3. Возвращает полную информацию
        """
        # Поиск
        results = await self._search_movie(query)
        if not results:
            return None

        # первый фильм
        first_movie = results[0]
        movie_id = first_movie.get("id")
        if not movie_id:
            return None

        # детальную информацию
        details = await self._get_movie_details(movie_id)
        return details



tmdb_service = TMDBService()