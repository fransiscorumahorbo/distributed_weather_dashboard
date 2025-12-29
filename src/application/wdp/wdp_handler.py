from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional
import logging
from src.dto.dto import WeatherDataDTO, WeatherRequestDTO
from cache import ICache, CacheKey
from wdp_proxy import IWDPProxy


class IWDP(ABC):
    @abstractmethod
    def get_weather(self, request: WeatherRequestDTO, request_id: str, api_id: int) -> Optional[WeatherDataDTO]:
        pass


class WDPHandler(IWDP):
    """
    Entry-Point des WeatherDataProviders.
    Nutzt Cache + Proxy (zur Middleware) um WeatherDataDTOs zu liefern.
    """

    def __init__(self, cache: ICache, proxy: IWDPProxy) -> None:
        self._cache = cache
        self._proxy = proxy
        self._log = logging.getLogger(self.__class__.__name__)

    def get_weather(self, request: WeatherRequestDTO, request_id: str, api_id: int) -> WeatherDataDTO | None:
        self._log.info(
            "[%s] WDP start city=%s country=%s tz=%s date=%s",
            request_id, request.city, request.country, request.timezone, request.local_date
        )

        key = CacheKey(
            api_id=api_id,
            lat=request.lat,
            lon=request.lon,
        )

        cached = self._cache.get(key, request_id=request_id)
        if cached is not None:
            self._log.info("[%s] WDP using cached api_id=%s", request_id, api_id)
            return cached


        self._log.info("[%s] WDP cache miss -> proxy api_id=%s", request_id, api_id)
        dto = self._proxy.fetch_from_api(api_id, request, request_id)

        # None => partial
        if dto is None:
            self._log.warning("[%s] WDP got None (partial) api_id=%s", request_id, api_id)
            return None

        # Cache speichern
        self._cache.put(key, dto, request_id=request_id)
        result = dto

        return result