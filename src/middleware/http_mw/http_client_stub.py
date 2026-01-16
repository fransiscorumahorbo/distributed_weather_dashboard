from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Any
import logging
import os
import requests
from urllib.parse import quote

from src.contracts.dto import WeatherDataDTO
from src.middleware.http_mw.circuit_breaker import CircuitBreaker, CircuitBreakerConfig, CircuitOpenError


@dataclass(frozen=True)
class ProviderConfig:
    """
    Konfiguration pro externer Wetter-API.
    provider_id: int  (1..3)
    name: str         (für sources + CircuitBreaker-Key)
    base_url: str     (Root URL)
    """
    provider_id: int
    name: str
    base_url: str


class HttpClientStub:
    """
    HTTP_MW-Komponente auf der External-API-Seite.
    - verwaltet Provider-Registry (1..3 -> Config)
    - ruft externe API über CircuitBreaker auf
    - unmarshallt API Responses in WeatherDataDTO
    - liefert bei Fehlern/OPEN Circuit -> None (Partial Result)
    """

    def __init__(
        self,
        providers: Optional[Dict[int, ProviderConfig]] = None,
        circuit_breaker: Optional[CircuitBreaker] = None,
        session: Optional[requests.Session] = None,
    ) -> None:
        self._log = logging.getLogger("HttpClientStub")
        self._session = session or requests.Session()

        self._providers: Dict[int, ProviderConfig] = providers or {
            1: ProviderConfig(1, "Open-Meteo", "https://api.open-meteo.com"),
            2: ProviderConfig(2, "Bright Sky", "https://api.brightsky.dev"),
            3: ProviderConfig(3, "WeatherAPI.com", "http://api.weatherapi.com"),
        }

        # CircuitBreaker pro Provider-State intern
        self._cb = circuit_breaker or CircuitBreaker(
            CircuitBreakerConfig(
                max_retries=3,
                base_backoff_s=1.0,
                failure_threshold=5,
                open_seconds=60,
            )
        )

        self._weatherapi_key = os.getenv("WEATHERAPI_KEY", "").strip()

    # --------------------------------------------------------------------- #
    # Public API
    # --------------------------------------------------------------------- #

    def invoke(
        self,
        request_id: str,
        provider_id: int,
        city: str,
        country: str,
        lat: float,
        lon: float,
        timezone: str,
        local_date: str
    ) -> Optional[WeatherDataDTO]:
        """
        Ruft genau EINE externe API ab (provider_id 1..3) und liefert ein DTO.
        Bei Fehlern: None (=> Partial Result)
        """
        if provider_id not in self._providers:
            self._log.error("[%s] Unknown provider_id=%s", request_id, provider_id)
            return None

        provider = self._providers[provider_id]
        self._log.info("[%s] invoke provider=%s city=%s country=%s", request_id, provider.name, city, country)

        try:
            if provider_id == 1:
                return self._invoke_open_meteo(request_id, provider, city, country, lat, lon, local_date)
            if provider_id == 2:
                return self._invoke_bright_sky(request_id, provider, city, country, lat, lon, timezone, local_date)
            if provider_id == 3:
                return self._invoke_weatherapi(request_id, provider, city, country, lat, lon, local_date)

            return None

        except CircuitOpenError:
            self._log.warning("[%s] provider=%s blocked by OPEN circuit", request_id, provider.name)
            return None
        except Exception as exc:
            self._log.exception("[%s] provider=%s failed: %s", request_id, provider.name, exc)
            return None

    # --------------------------------------------------------------------- #
    # Provider-specific implementations
    # --------------------------------------------------------------------- #

    def _invoke_open_meteo(
        self,
        request_id: str,
        provider: ProviderConfig,
        city: str,
        country: str,
        lat: float,
        lon: float,
        local_date: str
    ) -> Optional[WeatherDataDTO]:
        # Open-Meteo kann timezone=auto, aber wir geben trotzdem timezone weiter wenn vorhanden
        tz_param = "auto"

        url = (
            f"{provider.base_url}/v1/forecast"
            f"?latitude={lat}"
            f"&longitude={lon}"
            f"&hourly=temperature_2m,relative_humidity_2m,precipitation"
            f"&timezone={quote(tz_param)}"
            f"&forecast_days=1"
        )

        def http_call() -> requests.Response:
            self._log.debug("[%s] Open-Meteo GET %s", request_id, url)
            return self._session.get(
                url,
                timeout=(5, 10),
                headers={"User-Agent": "vsp-weather/1.0"},
            )

        resp = self._cb.execute(request_id=request_id, key=provider.name, http_call=http_call)
        data = resp.json()

        hourly = data.get("hourly", {}) or {}
        times = hourly.get("time", []) or []
        temp = hourly.get("temperature_2m", []) or []
        hum = hourly.get("relative_humidity_2m", []) or []
        prec = hourly.get("precipitation", []) or []

        dto = WeatherDataDTO(
            city=city,
            country=country,
            source=provider.name,
            time=self._ensure_len24_str(times),
            temperature=self._ensure_len24_float(temp),
            humidity=self._ensure_len24_float(hum),
            precipitation=self._ensure_len24_float(prec),
            local_date=local_date,
        )
        return dto

    def _invoke_bright_sky(
        self,
        request_id: str,
        provider: ProviderConfig,
        city: str,
        country: str,
        lat: float,
        lon: float,
        timezone: Optional[str],
        local_date: str,
    ) -> Optional[WeatherDataDTO]:
        # BrightSky: tz ist relevant. Wenn nicht geliefert -> über timezonefinder ermitteln.
        tz = timezone
        if not tz:
            self._log.warning("[%s] BrightSky timezone missing and could not be determined", request_id)
            return None

        url = (
            f"{provider.base_url}/weather"
            f"?date={local_date}"
            f"&lat={lat}"
            f"&lon={lon}"
            f"&tz={quote(tz)}"
        )

        def http_call() -> requests.Response:
            self._log.debug("[%s] BrightSky GET %s", request_id, url)
            return self._session.get(url, timeout=10)

        resp = self._cb.execute(request_id=request_id, key=provider.name, http_call=http_call)
        data = resp.json()

        weather = data.get("weather", []) or []
        # BrightSky liefert ggf. 25 Einträge (00:00 bis 00:00 nächster Tag). Wir nehmen die ersten 24.
        times: List[str] = []
        temp: List[float] = []
        hum: List[float] = []
        prec: List[float] = []

        for entry in weather[:24]:
            times.append(str(entry.get("timestamp", ""))[:16])  # grob auf "YYYY-MM-DDTHH:MM"
            temp.append(self._to_float(entry.get("temperature")))
            hum.append(self._to_float(entry.get("relative_humidity")))
            prec.append(self._to_float(entry.get("precipitation")))

        dto = WeatherDataDTO(
            city=city,
            country=country,
            source=provider.name,
            time=self._ensure_len24_str(times),
            temperature=self._ensure_len24_float(temp),
            humidity=self._ensure_len24_float(hum),
            precipitation=self._ensure_len24_float(prec),
            local_date=local_date,
        )
        return dto

    def _invoke_weatherapi(
        self,
        request_id: str,
        provider: ProviderConfig,
        city: str,
        country: str,
        lat: float,
        lon: float,
        local_date: str,
    ) -> Optional[WeatherDataDTO]:
        if not self._weatherapi_key:
            self._log.error("[%s] WEATHERAPI_KEY env var missing -> cannot call WeatherAPI.com", request_id)
            return None

        # WeatherAPI: q=lat,lon ; days=1 ; hour[] enthält 24h
        url = (
            f"{provider.base_url}/v1/forecast.json"
            f"?key={self._weatherapi_key}"
            f"&q={lat},{lon}"
            f"&days=1"
            f"&aqi=no"
            f"&alerts=no"
        )

        def http_call() -> requests.Response:
            self._log.debug("[%s] WeatherAPI GET %s", request_id, url)
            return self._session.get(url, timeout=10)

        resp = self._cb.execute(request_id=request_id, key=provider.name, http_call=http_call)
        data = resp.json()

        forecast_days = (data.get("forecast", {}) or {}).get("forecastday", []) or []
        if not forecast_days:
            self._log.warning("[%s] WeatherAPI: no forecastday in response", request_id)
            return None

        hours = (forecast_days[0] or {}).get("hour", []) or []
        times: List[str] = []
        temp: List[float] = []
        hum: List[float] = []
        prec: List[float] = []

        for entry in hours[:24]:
            # entry["time"] ist "YYYY-MM-DD HH:MM"
            t = str(entry.get("time", "")).replace(" ", "T")
            times.append(t[:16])
            temp.append(self._to_float(entry.get("temp_c")))
            hum.append(self._to_float(entry.get("humidity")))
            prec.append(self._to_float(entry.get("precip_mm")))

        dto = WeatherDataDTO(
            city=city,
            country=country,
            source=provider.name,
            time=self._ensure_len24_str(times),
            temperature=self._ensure_len24_float(temp),
            humidity=self._ensure_len24_float(hum),
            precipitation=self._ensure_len24_float(prec),
            local_date=local_date,
        )
        return dto

    # --------------------------------------------------------------------- #
    # Hilfsmethoden
    # --------------------------------------------------------------------- #

    def _to_float(self, v: Any) -> float:
        # BrightSky hat häufig nulls, WeatherAPI könnte strings liefern
        try:
            if v is None:
                return float("nan")
            return float(v)
        except Exception:
            return float("nan")

    def _ensure_len24_str(self, arr: List[Any]) -> List[str]:
        out = [str(x) for x in (arr or [])]
        if len(out) >= 24:
            return out[:24]
        return out + [""] * (24 - len(out))

    def _ensure_len24_float(self, arr: List[Any]) -> List[float]:
        out = [self._to_float(x) for x in (arr or [])]
        if len(out) >= 24:
            return out[:24]
        return out + [float("nan")] * (24 - len(out))