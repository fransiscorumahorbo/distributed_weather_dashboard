from __future__ import annotations

import logging

from src.middleware.http_mw.http_server_stub import HttpServerStub, AssetBundle, HtmlResponse
from src.application.view.view import View

log = logging.getLogger("ViewHttpSkeletonStub")


class ViewHttpSkeletonStub:
    """
    Application Stub auf Server-Seite (HTTP).
    Registriert die reale View-Implementierung als Callables in der HTTP-Middleware.

    Vergleich Lampe-Beispiel:
      - LampeApplicationStub.register() -> skeleton.register("toggle", ...)
      - Hier: ViewHttpSkeletonStub.register() -> http_server_stub.register("getIndexBundle", ...)
    """

    def __init__(self, view: View, http_server_stub: HttpServerStub) -> None:
        self._view = view
        self._http = http_server_stub

    def register(self) -> None:
        """
        Registriert alle View-Methoden, die die HTTP-Middleware per registry aufrufen darf.
        """

        # ---------------------------------------------------------
        # getIndexBundle(): keine Parameter
        # ---------------------------------------------------------
        def get_index_bundle() -> AssetBundle:
            log.info("[ViewHttpSkeletonStub] call view.getIndexBundle()")
            return self._view.getIndexBundle()

        self._http.register("getIndexBundle", get_index_bundle)

        # ---------------------------------------------------------
        # getAggregatedWeatherHtml(request_id, city, country): 3 Parameter
        # ---------------------------------------------------------
        def get_aggregated_weather_html(request_id: str, city: str, country: str) -> HtmlResponse:
            log.info(
                "[ViewHttpSkeletonStub] call view.getAggregatedWeatherHtml(request_id=%s, city=%s, country=%s)",
                request_id, city, country
            )
            return self._view.getAggregatedWeatherHtml(request_id=request_id, city=city, country=country)

        self._http.register("getAggregatedWeatherHtml", get_aggregated_weather_html)

        log.info("[ViewHttpSkeletonStub] Registered all HTTP-view methods")