from __future__ import annotations
import logging
from typing import Optional

from src.contracts.dto import WeatherDataDTO, WeatherRequestDTO
from src.application.wdp.wdp_proxy import IWDPProxy
from src.middleware.http_mw.http_client_stub import HttpClientStub


class WdpHttpProxyStub(IWDPProxy):
    """
    Application Stub auf Client-Seite.
    Implementiert IWDPProxy und delegiert an HTTP_MW (HttpClientStub).
    """

    def __init__(self, http_client_stub: HttpClientStub) -> None:
        self._http = http_client_stub
        self._log = logging.getLogger(self.__class__.__name__)

    def fetch_from_api(self, api_id: int, request: WeatherRequestDTO, request_id: str) -> Optional[WeatherDataDTO]:
        self._log.info("[%s] WdpHttpProxyStub -> HTTP_MW invoke api_id=%s", request_id, api_id)

        return self._http.invoke(
            request_id=request_id,
            provider_id=api_id,
            city=request.city,
            country=request.country,
            lat=request.lat,
            lon=request.lon,
            timezone=request.timezone,
            local_date=request.local_date,
        )