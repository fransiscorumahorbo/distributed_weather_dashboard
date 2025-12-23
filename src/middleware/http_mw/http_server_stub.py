from __future__ import annotations

import csv
import os
import uuid
import logging
from dataclasses import dataclass
from typing import Callable, Dict, Any, Optional, List

from flask import Flask, request, jsonify, Response


# ---------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s"
)
log = logging.getLogger("HTTP_Server_Stub")


# ---------------------------------------------------------------------
# Datatypes expected from View (kept minimal)
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class AssetBundle:
    index_html: bytes
    script_js: bytes
    style_css: bytes
    worldcities_csv: bytes


@dataclass(frozen=True)
class HtmlResponse:
    status_code: int
    html: bytes


# ---------------------------------------------------------------------
# HTTP Server Stub (Middleware)
# ---------------------------------------------------------------------

class HttpServerStub:
    """
    HTTP-Middleware auf der View-Seite.

    Aufgaben:
    - bietet register(method_name, callable) für Application/View-Methoden
    - stellt HTTP-Endpunkte bereit
    - ruft für Business-Requests (nur /weather) Callables auf
    - liefert statische Assets (html/js/css/csv) aus, idealerweise gecached

    WICHTIG: request_id wird NUR für /weather erzeugt.
    """

    def __init__(self, host: str = "0.0.0.0", port: int = 5001):
        self._registry: Dict[str, Callable[..., Any]] = {}
        self._app = Flask(__name__)
        self._host = host
        self._port = port

        # Assets werden einmalig gecached, sobald sie das erste Mal angefordert werden.
        self._asset_cache: Optional[AssetBundle] = None

        # Für /autocomplete: Liste von Städten, wird aus AssetBundle.worldcities_csv geladen
        self._cities: List[dict] = []

        self._setup_routes()

    # ---------------------------------------------------------
    # Registry API
    # ---------------------------------------------------------

    def register(self, method_name: str, callable_fn: Callable[..., Any]) -> None:
        """
        Registriert ein Callable für einen Methodennamen.
        Die View (Application) nutzt das beim Start, um ihre Methoden anzubieten.
        """
        self._registry[method_name] = callable_fn
        log.info("[HTTP Server Stub] Registered: %s", method_name)

    def _call(self, method_name: str, *args, **kwargs) -> Any:
        """
        Ruft ein registriertes Callable anhand des Methodennamens auf.
        """
        if method_name not in self._registry:
            raise KeyError(f"Method '{method_name}' not registered")
        return self._registry[method_name](*args, **kwargs)

    # ---------------------------------------------------------
    # Asset handling / caching
    # ---------------------------------------------------------

    def _ensure_assets_loaded(self) -> AssetBundle:
        """
        Holt die Assets genau einmal aus der Application (View) und cached sie.
        Gleichzeitig wird daraus die Autocomplete-Stadtliste aufgebaut.
        """
        if self._asset_cache is None:
            # Keine request_id nötig: statische Dateien, keine fachliche Verarbeitung
            log.info("Loading AssetBundle from view (cached afterwards)")
            bundle: AssetBundle = self._call("getIndexBundle")
            self._asset_cache = bundle
            self._cities = self._parse_cities_csv(bundle.worldcities_csv)
            log.info("AssetBundle cached; cities loaded for autocomplete: %d", len(self._cities))
        return self._asset_cache

    def _parse_cities_csv(self, csv_bytes: bytes) -> List[dict]:
        """
        CSV Bytes -> Liste von dicts für Autocomplete (city, country, lat, lon).
        """
        cities: List[dict] = []
        text = csv_bytes.decode("utf-8", errors="replace").splitlines()
        reader = csv.DictReader(text)
        for row in reader:
            city = row.get("city")
            country = row.get("country")
            lat = row.get("lat")
            lon = row.get("lng")
            if city and country and lat and lon:
                try:
                    cities.append({
                        "city": city,
                        "country": country,
                        "lat": float(lat),
                        "lon": float(lon),
                    })
                except ValueError:
                    # ignore invalid lines
                    pass
        return cities

    # ---------------------------------------------------------
    # HTTP Routes
    # ---------------------------------------------------------

    def _setup_routes(self) -> None:
        app = self._app

        @app.get("/")
        def index() -> Response:
            log.info("GET / (static)")
            bundle = self._ensure_assets_loaded()
            return Response(bundle.index_html, status=200, mimetype="text/html")

        @app.get("/static/script.js")
        def script_js() -> Response:
            log.info("GET /static/script.js (static)")
            bundle = self._ensure_assets_loaded()
            return Response(bundle.script_js, status=200, mimetype="text/javascript")

        @app.get("/static/style.css")
        def style_css() -> Response:
            log.info("GET /static/style.css (static)")
            bundle = self._ensure_assets_loaded()
            return Response(bundle.style_css, status=200, mimetype="text/css")

        @app.get("/data/worldcities.csv")
        def worldcities() -> Response:
            log.info("GET /data/worldcities.csv (static)")
            bundle = self._ensure_assets_loaded()
            return Response(bundle.worldcities_csv, status=200, mimetype="text/csv")

        @app.get("/autocomplete")
        def autocomplete() -> Response:
            log.info("GET /autocomplete (static-ish)")
            bundle = self._ensure_assets_loaded()  # ensures cities list is ready
            _ = bundle  # just to emphasize: we don't need it further here

            q = request.args.get("q", "").strip().lower()
            if len(q) < 2:
                return jsonify([])

            results = []
            for c in self._cities:
                if q in c["city"].lower():
                    results.append({"city": c["city"], "country": c["country"]})
                if len(results) >= 10:
                    break

            return jsonify(results)

        @app.get("/weather")
        def weather() -> Response:
            # request_id ist NUR hier relevant (fachlicher Request)
            request_id = self._new_request_id()
            city = request.args.get("city")
            country = request.args.get("country")

            log.info("[request_id=%s] GET /weather city=%s country=%s", request_id, city, country)

            if not city or not country:
                return Response(b"Missing parameter city/country", status=400, mimetype="text/plain")

            # Call View via registry: View entscheidet result vs error
            # Signatur: getAggregatedWeatherHtml(request_id, city, country) -> HtmlResponse
            html_resp: HtmlResponse = self._call("getAggregatedWeatherHtml", request_id, city, country)

            return Response(html_resp.html, status=html_resp.status_code, mimetype="text/html")

    # ---------------------------------------------------------
    # Helpers
    # ---------------------------------------------------------

    def _new_request_id(self) -> str:
        return str(uuid.uuid4())

    # ---------------------------------------------------------
    # Run
    # ---------------------------------------------------------

    def run(self) -> None:
        """
        Startet den HTTP-Server (Middleware).
        """
        log.info("Starting HTTP_Server_Stub on %s:%d", self._host, self._port)
        self._app.run(debug=True, host=self._host, port=self._port)