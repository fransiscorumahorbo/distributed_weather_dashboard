from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Any, Dict, List

_THIS_FILE = Path(__file__).resolve()

_WDP_DIR = _THIS_FILE.parents[3] / "src" / "application" / "wdp"

if _WDP_DIR.exists():
    sys.path.insert(0, str(_WDP_DIR))


# ---------------------------------------------------------------------
# Imports aus deinem Projekt
# ---------------------------------------------------------------------

from src.application.wdp.cache import CacheKey, InMemoryTTLCache  # type: ignore
from wdp_handler import WDPHandler  # type: ignore

from src.contracts.dto import WeatherDataDTO, WeatherRequestDTO
from src.contracts.interfaces import WDPCallback


# ---------------------------------------------------------------------
# Test helpers / fakes
# ---------------------------------------------------------------------

def make_24_times(date: str = "2025-12-29") -> List[str]:
    return [f"{date}T{h:02d}:00" for h in range(24)]


def make_weather_dto(
    *,
    city: str = "Hamburg",
    country: str = "DE",
    source: str = "X",
    local_date: str = "2025-12-29",
) -> WeatherDataDTO:
    return WeatherDataDTO(
        city=city,
        country=country,
        source=source,
        time=make_24_times(local_date),
        temperature=[float(h) for h in range(24)],
        humidity=[50.0] * 24,
        precipitation=[0.1] * 24,
        local_date=local_date,
    )


@dataclass
class CallbackCall:
    request_id: str
    api_id: int
    result: Optional[WeatherDataDTO]
    error: Optional[str]


class RecordingCallback(WDPCallback):
    def __init__(self) -> None:
        self.calls: List[CallbackCall] = []

    def on_weather_ready(
        self,
        *,
        request_id: str,
        api_id: int,
        result: Optional[WeatherDataDTO],
        error: Optional[str] = None,
    ) -> None:
        self.calls.append(CallbackCall(request_id, api_id, result, error))


class SpyProxy:
    def __init__(self, *, result: Optional[WeatherDataDTO] = None, exc: Optional[Exception] = None) -> None:
        self.result = result
        self.exc = exc
        self.calls: List[Dict[str, Any]] = []

    def fetch_from_api(self, api_id: int, request: WeatherRequestDTO, request_id: str) -> Optional[WeatherDataDTO]:
        self.calls.append({"api_id": api_id, "request": request, "request_id": request_id})
        if self.exc is not None:
            raise self.exc
        return self.result


# ---------------------------------------------------------------------
# Cache tests
# ---------------------------------------------------------------------

def test_cache_miss_returns_none():
    cache = InMemoryTTLCache(ttl_seconds=60)
    key = CacheKey(api_id=1, lat=1.0, lon=2.0)

    out = cache.get(key, request_id="r1")
    assert out is None


def test_cache_put_then_hit_returns_value():
    cache = InMemoryTTLCache(ttl_seconds=60)
    key = CacheKey(api_id=1, lat=1.0, lon=2.0)

    dto = make_weather_dto(source="Open-Meteo")
    cache.put(key, dto, request_id="r2")

    out = cache.get(key, request_id="r2")
    assert out == dto


def test_cache_stale_entry_is_removed_and_returns_none():
    cache = InMemoryTTLCache(ttl_seconds=1)
    key = CacheKey(api_id=1, lat=1.0, lon=2.0)

    dto = make_weather_dto(source="Open-Meteo")
    cache.put(key, dto, request_id="r3")

    # "stale" simulieren: inserted_at_utc künstlich weit in die Vergangenheit setzen
    entry = cache._store[key]  # absichtlich: wir testen TTL-Verhalten
    from datetime import datetime, timezone, timedelta
    entry.inserted_at_utc = datetime.now(timezone.utc) - timedelta(seconds=999)

    out = cache.get(key, request_id="r3")
    assert out is None
    assert key not in cache._store  # sollte entfernt worden sein


def test_cache_invalidate_removes_key():
    cache = InMemoryTTLCache(ttl_seconds=60)
    key = CacheKey(api_id=1, lat=1.0, lon=2.0)

    dto = make_weather_dto(source="Open-Meteo")
    cache.put(key, dto, request_id="r4")

    assert key in cache._store
    cache.invalidate(key, request_id="r4")
    assert key not in cache._store


# ---------------------------------------------------------------------
# WDPHandler tests (void + callback)
# ---------------------------------------------------------------------

def test_wdphandler_cache_hit_short_circuits_proxy_and_calls_callback_once():
    cache = InMemoryTTLCache(ttl_seconds=60)
    cached = make_weather_dto(source="Cached")
    key = CacheKey(api_id=2, lat=53.55, lon=10.0)
    cache.put(key, cached, request_id="r10")

    proxy = SpyProxy(result=make_weather_dto(source="ShouldNotBeUsed"))
    cb = RecordingCallback()

    handler = WDPHandler(cache=cache, proxy=proxy)

    req = WeatherRequestDTO(
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-12-29",
    )

    handler.get_weather(request=req, request_id="r10", api_id=2, callback=cb)

    assert len(proxy.calls) == 0
    assert len(cb.calls) == 1
    assert cb.calls[0].request_id == "r10"
    assert cb.calls[0].api_id == 2
    assert cb.calls[0].result == cached
    assert cb.calls[0].error is None


def test_wdphandler_cache_miss_proxy_returns_none_calls_callback_with_none_and_no_error():
    cache = InMemoryTTLCache(ttl_seconds=60)
    proxy = SpyProxy(result=None)
    cb = RecordingCallback()

    handler = WDPHandler(cache=cache, proxy=proxy)

    req = WeatherRequestDTO(
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-12-29",
    )

    handler.get_weather(request=req, request_id="r11", api_id=1, callback=cb)

    assert len(proxy.calls) == 1
    assert len(cb.calls) == 1
    assert cb.calls[0].result is None
    assert cb.calls[0].error is None

    # Cache bleibt leer (kein put)
    key = CacheKey(api_id=1, lat=53.55, lon=10.0)
    assert cache.get(key, request_id="r11") is None


def test_wdphandler_cache_miss_proxy_returns_dto_puts_cache_and_calls_callback():
    cache = InMemoryTTLCache(ttl_seconds=60)
    dto = make_weather_dto(source="Open-Meteo")
    proxy = SpyProxy(result=dto)
    cb = RecordingCallback()

    handler = WDPHandler(cache=cache, proxy=proxy)

    req = WeatherRequestDTO(
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-12-29",
    )

    handler.get_weather(request=req, request_id="r12", api_id=1, callback=cb)

    assert len(proxy.calls) == 1
    assert len(cb.calls) == 1
    assert cb.calls[0].result == dto
    assert cb.calls[0].error is None

    # Cache wurde befüllt
    key = CacheKey(api_id=1, lat=53.55, lon=10.0)
    assert cache.get(key, request_id="r12") == dto


def test_wdphandler_proxy_exception_calls_callback_with_error_and_none_result():
    cache = InMemoryTTLCache(ttl_seconds=60)
    proxy = SpyProxy(exc=RuntimeError("boom"))
    cb = RecordingCallback()

    handler = WDPHandler(cache=cache, proxy=proxy)

    req = WeatherRequestDTO(
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-12-29",
    )

    handler.get_weather(request=req, request_id="r13", api_id=3, callback=cb)

    assert len(proxy.calls) == 1
    assert len(cb.calls) == 1
    assert cb.calls[0].result is None
    assert cb.calls[0].error is not None
    assert "boom" in cb.calls[0].error


# ---------------------------------------------------------------------
# Run file directly
# ---------------------------------------------------------------------

if __name__ == "__main__":
    import pytest as _pytest
    raise SystemExit(_pytest.main(["-q", __file__]))