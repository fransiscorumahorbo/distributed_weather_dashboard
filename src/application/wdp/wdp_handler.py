from __future__ import annotations

import logging
from typing import Optional

from src.application.wdp.cache import ICache, CacheKey
from src.contracts.dto import WeatherDataDTO, WeatherRequestDTO
from src.contracts.interfaces import IWDP, WDPCallback


from src.application.wdp.wdp_proxy import IWDPProxy


class WDPHandler(IWDP):
    def __init__(self, cache: ICache, proxy: IWDPProxy) -> None:
        self._cache = cache
        self._proxy = proxy
        self._log = logging.getLogger(self.__class__.__name__)

    def get_weather(
        self,
        *,
        request: WeatherRequestDTO,
        request_id: str,
        api_id: int,
        callback: WDPCallback,
    ) -> None:
        self._log.info("[%s] WDP start api_id=%s", request_id, api_id)

        key = CacheKey(api_id=api_id, lat=request.lat, lon=request.lon)

        cached: Optional[WeatherDataDTO] = self._cache.get(key, request_id=request_id)
        if cached is not None:
            callback.on_weather_ready(request_id=request_id, api_id=api_id, result=cached, error=None)
            return

        try:
            dto = self._proxy.fetch_from_api(api_id, request, request_id)

            if dto is None:
                callback.on_weather_ready(request_id=request_id, api_id=api_id, result=None, error=None)
                return

            self._cache.put(key, dto, request_id=request_id)
            callback.on_weather_ready(request_id=request_id, api_id=api_id, result=dto, error=None)

        except Exception as exc:
            self._log.exception("[%s] WDP error api_id=%s: %s", request_id, api_id, exc)
            callback.on_weather_ready(request_id=request_id, api_id=api_id, result=None, error=str(exc))