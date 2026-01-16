from __future__ import annotations

import json
import time
import pytest
import requests

from src.middleware.http_mw.http_client_stub import HttpClientStub, ProviderConfig
from src.middleware.http_mw.circuit_breaker import (
    CircuitBreaker,
    CircuitBreakerConfig,
    CircuitOpenError,
)


# -----------------------------
# Hilfsmethoden
# -----------------------------

def make_response(payload: dict, status_code: int = 200) -> requests.Response:
    r = requests.Response()
    r.status_code = status_code
    r._content = json.dumps(payload).encode("utf-8")
    r.headers["Content-Type"] = "application/json"
    r.url = "http://test.local"
    return r


class FakeSession:
    """
    Minimal requests.Session stub.
    Wir speichern die letzte URL und geben eine vorbereitete Response zurück.
    """
    def __init__(self):
        self.last_url = None
        self.timeout = None
        self._next_response: requests.Response | None = None

    def set_next_response(self, resp: requests.Response) -> None:
        self._next_response = resp

    def get(self, url, timeout=None, headers=None, **kwargs):
        self.last_url = url
        self.timeout = timeout
        if self._next_response is None:
            raise RuntimeError("FakeSession: no response configured")
        return self._next_response


# -----------------------------
# HttpClientStub tests
# -----------------------------

def test_invoke_unknown_provider_returns_none():
    stub = HttpClientStub(providers={})
    out = stub.invoke(
        request_id="r1",
        provider_id=999,
        city="X",
        country="Y",
        lat=1.0,
        lon=2.0,
        timezone="Europe/Berlin",
        local_date="2025-01-01",
    )
    assert out is None


def test_open_meteo_success_builds_dto_len24():
    sess = FakeSession()
    sess.set_next_response(
        make_response({
            "hourly": {
                "time": [f"2025-01-01T{h:02d}:00" for h in range(24)],
                "temperature_2m": list(range(24)),
                "relative_humidity_2m": [50.0] * 24,
                "precipitation": [0.1] * 24,
            }
        })
    )

    # CircuitBreaker so konfigurieren, dass er nicht schläft/aufmacht
    cb = CircuitBreaker(CircuitBreakerConfig(max_retries=1, failure_threshold=999, open_seconds=1))

    stub = HttpClientStub(
        providers={1: ProviderConfig(1, "Open-Meteo", "https://api.open-meteo.com")},
        circuit_breaker=cb,
        session=sess,
    )

    dto = stub.invoke(
        request_id="r2",
        provider_id=1,
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-01-01",
    )

    assert dto is not None
    assert dto.source == "Open-Meteo"
    assert len(dto.time) == 24
    assert len(dto.temperature) == 24
    assert len(dto.humidity) == 24
    assert len(dto.precipitation) == 24
    assert dto.time[0].startswith("2025-01-01T00")


def test_bright_sky_missing_timezone_returns_none():
    sess = FakeSession()
    cb = CircuitBreaker(CircuitBreakerConfig(max_retries=1, failure_threshold=999, open_seconds=1))

    stub = HttpClientStub(
        providers={2: ProviderConfig(2, "Bright Sky", "https://api.brightsky.dev")},
        circuit_breaker=cb,
        session=sess,
    )

    dto = stub.invoke(
        request_id="r3",
        provider_id=2,
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="",          # <- fehlt
        local_date="2025-01-01",
    )
    assert dto is None


def test_weatherapi_missing_key_returns_none(monkeypatch):
    sess = FakeSession()
    cb = CircuitBreaker(CircuitBreakerConfig(max_retries=1, failure_threshold=999, open_seconds=1))

    # Sicherstellen, dass ENV leer ist
    monkeypatch.delenv("WEATHERAPI_KEY", raising=False)

    stub = HttpClientStub(
        providers={3: ProviderConfig(3, "WeatherAPI.com", "http://api.weatherapi.com")},
        circuit_breaker=cb,
        session=sess,
    )

    dto = stub.invoke(
        request_id="r4",
        provider_id=3,
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-01-01",
    )
    assert dto is None


def test_invoke_returns_none_when_circuit_open():
    class AlwaysOpenCB:
        def execute(self, request_id: str, key: str, http_call):
            raise CircuitOpenError("open")

    sess = FakeSession()
    stub = HttpClientStub(
        providers={1: ProviderConfig(1, "Open-Meteo", "https://api.open-meteo.com")},
        circuit_breaker=AlwaysOpenCB(),
        session=sess,
    )

    dto = stub.invoke(
        request_id="r5",
        provider_id=1,
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-01-01",
    )
    assert dto is None


def test_open_meteo_short_arrays_are_padded_to_24():
    sess = FakeSession()
    sess.set_next_response(
        make_response({
            "hourly": {
                "time": ["2025-01-01T00:00"],
                "temperature_2m": [1.0],
                "relative_humidity_2m": [50.0],
                "precipitation": [0.0],
            }
        })
    )

    cb = CircuitBreaker(CircuitBreakerConfig(max_retries=1, failure_threshold=999, open_seconds=1))

    stub = HttpClientStub(
        providers={1: ProviderConfig(1, "Open-Meteo", "https://api.open-meteo.com")},
        circuit_breaker=cb,
        session=sess,
    )

    dto = stub.invoke(
        request_id="r6",
        provider_id=1,
        city="Hamburg",
        country="DE",
        lat=53.55,
        lon=10.0,
        timezone="Europe/Berlin",
        local_date="2025-01-01",
    )

    assert dto is not None
    assert len(dto.time) == 24
    assert dto.time[0] == "2025-01-01T00:00"
    assert dto.time[1] == ""  # padding
    assert len(dto.temperature) == 24


# -----------------------------
# CircuitBreaker tests
# -----------------------------

def test_circuitbreaker_retries_then_succeeds(monkeypatch):
    # sleep ausknipsen für schnellen Test
    monkeypatch.setattr(time, "sleep", lambda s: None)

    cfg = CircuitBreakerConfig(max_retries=3, base_backoff_s=0.1, failure_threshold=5, open_seconds=60)
    cb = CircuitBreaker(cfg)

    calls = {"n": 0}

    def http_call():
        calls["n"] += 1
        if calls["n"] < 3:
            raise requests.Timeout("boom")
        return make_response({"ok": True}, 200)

    resp = cb.execute(request_id="c1", key="Open-Meteo", http_call=http_call)
    assert resp.status_code == 200
    assert calls["n"] == 3


def test_circuitbreaker_opens_after_threshold(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda s: None)

    cfg = CircuitBreakerConfig(max_retries=1, failure_threshold=2, open_seconds=999)
    cb = CircuitBreaker(cfg)

    def always_fail():
        raise requests.Timeout("fail")

    # 1. failed-call
    with pytest.raises(RuntimeError):
        cb.execute(request_id="c2", key="X", http_call=always_fail)

    # 2. failed-call -> should open
    with pytest.raises(RuntimeError):
        cb.execute(request_id="c3", key="X", http_call=always_fail)

    # now circuit is OPEN -> fail fast with CircuitOpenError
    with pytest.raises(CircuitOpenError):
        cb.execute(request_id="c4", key="X", http_call=always_fail)


def test_circuitbreaker_states_are_per_key(monkeypatch):
    monkeypatch.setattr(time, "sleep", lambda s: None)

    cfg = CircuitBreakerConfig(max_retries=1, failure_threshold=1, open_seconds=999)
    cb = CircuitBreaker(cfg)

    def fail():
        raise requests.Timeout("fail")

    # key A opens after one failed-call
    with pytest.raises(RuntimeError):
        cb.execute(request_id="c5", key="A", http_call=fail)
    with pytest.raises(CircuitOpenError):
        cb.execute(request_id="c6", key="A", http_call=fail)

    # key B is independent -> first call is not CircuitOpenError yet
    with pytest.raises(RuntimeError):
        cb.execute(request_id="c7", key="B", http_call=fail)


if __name__ == "__main__":
    import pytest as _pytest
    raise SystemExit(_pytest.main(["-q", __file__]))
