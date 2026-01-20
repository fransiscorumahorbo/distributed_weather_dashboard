from __future__ import annotations

import os
import csv
import threading
import logging
from dataclasses import dataclass
from typing import Optional, Dict, Any, Tuple

from jinja2 import Environment, FileSystemLoader, select_autoescape

from src.contracts.dto import AggregatedDTO
from src.contracts.interfaces import IRequestHandler, RequestHandlerCallback

log = logging.getLogger("View")


# ---------------------------------------------------------------------
# Types expected by HttpServerStub
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class AssetBundle:
    index_html: bytes
    script_js: bytes
    style_css: bytes
    worldcities_csv: bytes
    result_js: bytes


@dataclass(frozen=True)
class HtmlResponse:
    status_code: int
    html: bytes


# ---------------------------------------------------------------------
# Internal pending request state
# ---------------------------------------------------------------------

@dataclass
class _Pending:
    event: threading.Event
    result: Optional[AggregatedDTO] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------
# View
# ---------------------------------------------------------------------

class View(RequestHandlerCallback):
    """
    View:
    - baut beim Start einen Geo-Index: (city,country) -> (lat,lon)
    - getIndexBundle() liefert statische Assets
    - getAggregatedWeatherHtml(...) startet Controller async und wartet intern bis callback/timeout
    """

    def __init__(self, controller: IRequestHandler, timeout_s: float = 5.0) -> None:
        self._controller = controller
        self._timeout_s = timeout_s

        base_dir = os.path.dirname(__file__)
        self._templates_dir = os.path.join(base_dir, "templates")
        self._static_dir = os.path.join(base_dir, "static")
        self._data_dir = os.path.join(base_dir, "data")

        self._jinja = Environment(
            loader=FileSystemLoader(self._templates_dir),
            autoescape=select_autoescape(["html", "xml"]),
        )

        self._lock = threading.Lock()
        self._pending: Dict[str, _Pending] = {}

        # Geo-Index (beim Start gebaut)
        self._geo_index: Dict[Tuple[str, str], Tuple[float, float]] = {}
        self._build_geo_index_on_start()

    # -----------------------------------------------------------------
    # Aufgerufen von HttpServerStub
    # -----------------------------------------------------------------

    def getIndexBundle(self) -> AssetBundle:
        index_html = self._render_bytes("index.html", {})

        script_js = self._read_bytes(os.path.join(self._static_dir, "script.js"))
        style_css = self._read_bytes(os.path.join(self._static_dir, "style.css"))
        worldcities_csv = self._read_bytes(os.path.join(self._data_dir, "worldcities.csv"))
        result_js = self._read_bytes(os.path.join(self._static_dir, "result.js"))

        return AssetBundle(
            index_html=index_html,
            script_js=script_js,
            style_css=style_css,
            worldcities_csv=worldcities_csv,
            result_js=result_js,
        )

    def getAggregatedWeatherHtml(self, request_id: str, city: str, country: str) -> HtmlResponse:
        # 0) lat/lon aus dem Index holen
        try:
            lat, lon = self._lookup_lat_lon(city, country)
        except KeyError:
            html = self._render_bytes(
                "error_generic.html",
                {"message": f"Unknown city/country: {city}, {country}. Please use autocomplete."},
            )
            return HtmlResponse(status_code=400, html=html)
        except Exception as exc:
            html = self._render_bytes("error_generic.html", {"message": f"Failed to resolve city coordinates: {exc}"})
            return HtmlResponse(status_code=500, html=html)

        # 1) pending slot
        pending = _Pending(event=threading.Event())
        with self._lock:
            self._pending[request_id] = pending

        # 2) Controller async starten (void) + callback + lat/lon
        try:
            self._controller.get_aggregated_weather(
                request_id=request_id,
                city=city,
                country=country,
                lat=lat,
                lon=lon,
                callback=self,
            )
        except Exception as exc:
            with self._lock:
                self._pending.pop(request_id, None)
            html = self._render_bytes("error_generic.html", {"message": f"Controller start failed: {exc}"})
            return HtmlResponse(status_code=500, html=html)

        # 3) warten auf callback/timeout
        finished = pending.event.wait(timeout=self._timeout_s)

        with self._lock:
            self._pending.pop(request_id, None)

        if not finished:
            html = self._render_bytes(
                "error_timeout.html",
                {"city": city, "country": country, "timeout_s": self._timeout_s},
            )
            return HtmlResponse(status_code=504, html=html)

        if pending.error is not None:
            if pending.error == "timeout":
                html = self._render_bytes(
                    "error_timeout.html",
                    {"city": city, "country": country, "timeout_s": self._timeout_s},
                )
                return HtmlResponse(status_code=504, html=html)

            if pending.error == "unreachable":
                html = self._render_bytes("error_all_unreachable.html", {"city": city, "country": country})
                return HtmlResponse(status_code=503, html=html)

            html = self._render_bytes("error_generic.html", {"message": pending.error})
            return HtmlResponse(status_code=500, html=html)

        if pending.result is None:
            html = self._render_bytes("error_all_unreachable.html", {"city": city, "country": country})
            return HtmlResponse(status_code=503, html=html)

        html = self._render_bytes("result.html", {"data": pending.result})
        return HtmlResponse(status_code=200, html=html)

    # -----------------------------------------------------------------
    # Callback API (RequestHandlerCallback)
    # -----------------------------------------------------------------

    def on_aggregated_weather_ready(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        with self._lock:
            p = self._pending.get(request_id)

            if p is None:
                log.warning("[request_id=%s] callback received but no pending slot (timed out?)", request_id)
                return

            p.result = result
            p.error = error
            p.event.set()

    # -----------------------------------------------------------------
    # Geo Index
    # -----------------------------------------------------------------

    def _build_geo_index_on_start(self) -> None:
        """
        Baut beim Start einmalig:
          (city_lower, country_lower) -> (lat, lon)
        """
        path = os.path.join(self._data_dir, "worldcities.csv")
        csv_bytes = self._read_bytes(path)

        idx: Dict[Tuple[str, str], Tuple[float, float]] = {}
        lines = csv_bytes.decode("utf-8", errors="replace").splitlines()
        reader = csv.DictReader(lines)

        for row in reader:
            c = (row.get("city") or "").strip()
            co = (row.get("country") or "").strip()
            lat_s = (row.get("lat") or "").strip()
            lon_s = (row.get("lng") or row.get("lon") or "").strip()

            if not c or not co or not lat_s or not lon_s:
                continue

            try:
                lat = float(lat_s)
                lon = float(lon_s)
            except ValueError:
                continue

            key = (c.lower(), co.lower())
            if key not in idx:
                idx[key] = (lat, lon)

        self._geo_index = idx
        log.info("Geo index built on start: %d entries", len(self._geo_index))

    def _lookup_lat_lon(self, city: str, country: str) -> Tuple[float, float]:
        key = (city.strip().lower(), country.strip().lower())

        value = self._geo_index.get(key)
        if value is None:
            raise KeyError(key)
        return value

    # -----------------------------------------------------------------
    # Helfer
    # -----------------------------------------------------------------

    def _render_bytes(self, template_name: str, ctx: Dict[str, Any]) -> bytes:
        tpl = self._jinja.get_template(template_name)
        return tpl.render(**ctx).encode("utf-8")

    def _read_bytes(self, path: str) -> bytes:
        with open(path, "rb") as f:
            return f.read()