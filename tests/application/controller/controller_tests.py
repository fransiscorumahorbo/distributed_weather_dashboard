import time
from unittest.mock import Mock, patch

import pytest

from src.application.controller.request_handler import RequestHandler
from src.application.controller.state import RequestState
from src.application.controller.timezone_service import TimezoneService
from src.application.controller.wdp_facade import WDPFacade

# DTOs aus dem Contract-Layer
from src.contracts.dto import (
    WeatherRequestDTO,
    WeatherDataDTO,
    AggregatedDTO,
)

# ============================================================
# Hilfsmethode: Dummy View Callback
# ============================================================

# Simuliert die View,
# Speichert alle Callback-Aufrufe, damit später geprüft werden kann, ob (und wie oft) der Controller die View benachrichtigt hat
class DummyViewCallback:
    def __init__(self):
        self.calls = []

    def on_aggregated_weather_ready(self, *, request_id, result, error):
        self.calls.append({
            "request_id": request_id,
            "result": result,
            "error": error,
        })


# ============================================================
# state.py tests
# ============================================================

def test_request_state_defaults():
    """
    Testet, dass ein neu erstellter RequestState korrekt initialisiert wird.
    Alle Default-Werte (Flags, Timer) müssen im erwarteten Zustand sein.
    """
    cb = Mock()
    now = time.time()

    state = RequestState(
        request_id="r1",
        view_callback=cb,
        created_at=now,
        deadline_at=now + 5,
    )

    # Pflichtfelder
    assert state.request_id == "r1"
    assert state.view_callback == cb
    assert state.created_at == now
    assert state.deadline_at == now + 5

    # Default-Zustände
    assert state.aggregation_started is False
    assert state.responded is False
    assert state.timeout_timer is None


# ============================================================
# timezone_service.py tests
# ============================================================

def test_timezone_fallback_without_timezonefinder():
    """
    Falls timezonefinder nicht installiert ist (_tf = None),
    muss der Service immer auf 'UTC' zurückfallen.
    """
    tz = TimezoneService()
    tz._tf = None  # erzwingt Fallback
    assert tz.timezone_from_latlon(0.0, 0.0) == "UTC"


def test_timezonefinder_returns_none():
    """
    Wenn timezonefinder vorhanden ist, aber keine Timezone liefern kann,
    muss ebenfalls auf 'UTC' zurückgefallen werden.
    """
    tz = TimezoneService()
    tz._tf = Mock()
    tz._tf.timezone_at.return_value = None

    assert tz.timezone_from_latlon(10.0, 10.0) == "UTC"


def test_timezonefinder_exception():
    """
    Wenn timezonefinder intern eine Exception wirft,
    darf diese nicht weitergegeben werden.
    Stattdessen muss 'UTC' zurückgegeben werden.
    """
    tz = TimezoneService()
    tz._tf = Mock()
    tz._tf.timezone_at.side_effect = RuntimeError("boom")

    assert tz.timezone_from_latlon(10.0, 10.0) == "UTC"


@patch("src.application.controller.timezone_service.ZoneInfo")
def test_local_date_valid_timezone(mock_zoneinfo):
    """
    Testet, dass bei einer gültigen Timezone ein ISO-Datum
    im Format YYYY-MM-DD zurückgegeben wird.
    """
    mock_zoneinfo.return_value = None

    tz = TimezoneService()
    date = tz.local_date_iso("UTC")

    assert isinstance(date, str)
    assert len(date) == 10  # YYYY-MM-DD


@patch("src.application.controller.timezone_service.ZoneInfo")
def test_local_date_invalid_timezone_fallback(mock_zoneinfo):
    """
    Testet den Fallback bei ungültiger Timezone:
    - erster ZoneInfo-Aufruf wirft Exception
    - zweiter Aufruf (UTC) funktioniert
    """
    mock_zoneinfo.side_effect = [Exception("boom"), None]

    tz = TimezoneService()
    date = tz.local_date_iso("INVALID/TZ")

    assert isinstance(date, str)
    assert len(date) == 10


# ============================================================
# wdp_facade.py tests
# ============================================================

def make_weather_dto(source="api", temp=10):
    """
    Hilfsfunktion zum Erzeugen eines gültigen WeatherDataDTO
    für Tests.
    """
    return WeatherDataDTO(
        city="Berlin",
        country="DE",
        source=source,
        time="12:00",
        temperature=temp,
        humidity=50,
        precipitation=0.0,
        local_date="2026-01-01",
    )


def test_wdp_facade_collects_all_results():
    """
    Testet den Happy Path der WDPFacade:
    Wenn alle drei Provider-Ergebnisse eintreffen,
    muss genau ein Callback an den Controller erfolgen.
    """
    wdp = Mock()
    cb = Mock()

    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.5)

    req = WeatherRequestDTO(
        city="Berlin",
        country="DE",
        lat=1.0,
        lon=1.0,
        timezone="UTC",
        local_date="2026-01-01",
    )

    facade.get_all_weather(request_id="r1", request=req, callback=cb)

    # Simuliert Antworten aller drei Provider
    for api_id in (1, 2, 3):
        facade.on_weather_ready(
            request_id="r1",
            api_id=api_id,
            result=make_weather_dto(source=str(api_id), temp=api_id),
            error=None,
        )

    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_collect_timeout_partial_results():
    """
    Testet den Collect-Timeout:
    Wenn nicht alle Provider rechtzeitig antworten,
    muss trotzdem ein Callback erfolgen.
    """
    wdp = Mock()
    cb = Mock()

    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.1)

    req = WeatherRequestDTO(
        city="Paris",
        country="FR",
        lat=2.0,
        lon=2.0,
        timezone="UTC",
        local_date="2026-01-01",
    )

    facade.get_all_weather(request_id="timeout", request=req, callback=cb)

    # Warten bis Timeout greift
    time.sleep(0.15)

    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_wdp_exception_handled():
    """
    Testet, dass Exceptions beim Aufruf der Provider
    korrekt abgefangen werden und der Workflow nicht abbricht.
    """
    wdp = Mock()
    wdp.get_weather.side_effect = RuntimeError("fail")

    cb = Mock()
    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.1)

    req = WeatherRequestDTO(
        city="Rome",
        country="IT",
        lat=3.0,
        lon=3.0,
        timezone="UTC",
        local_date="2026-01-01",
    )

    facade.get_all_weather(request_id="err", request=req, callback=cb)

    time.sleep(0.15)

    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_ignores_late_callbacks():
    """
    Testet, dass nach Abschluss (alle Ergebnisse oder Timeout)
    eintreffende späte Provider-Callbacks ignoriert werden.
    """
    wdp = Mock()
    cb = Mock()

    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.5)

    req = WeatherRequestDTO(
        city="Vienna",
        country="AT",
        lat=4.0,
        lon=4.0,
        timezone="UTC",
        local_date="2026-01-01",
    )

    facade.get_all_weather(request_id="late", request=req, callback=cb)

    # Alle drei Provider liefern Ergebnisse → Abschluss
    for api_id in (1, 2, 3):
        facade.on_weather_ready(
            request_id="late",
            api_id=api_id,
            result=None,
            error=None,
        )

    # Später Callback muss ignoriert werden
    facade.on_weather_ready(
        request_id="late",
        api_id=1,
        result=None,
        error=None,
    )

    cb.on_wdp_results_ready.assert_called_once()


# ============================================================
# request_handler.py tests
# ============================================================

def _make_handler(timeout=0.2):
    """
    Hilfsfunktion zum Erzeugen eines RequestHandlers
    mit gemocktem TimezoneService, WDPFacade und Aggregator.
    """
    tz = Mock()
    tz.timezone_from_latlon.return_value = "UTC"
    tz.local_date_iso.return_value = "2026-01-01"

    return RequestHandler(
        timezone_service=tz,
        wdp_facade=Mock(),
        aggregator=Mock(),
        controller_timeout_s=timeout,
    )


def test_request_handler_happy_path():
    """
    Testet den vollständigen erfolgreichen Ablauf:
    View → RequestHandler → WDPFacade → Aggregator → View.
    """
    handler = _make_handler()
    view = DummyViewCallback()

    # Dummy-Zeitreihen (24h)
    hours = [f"{h:02d}:00" for h in range(24)]
    temperatures = [10.0] * 24
    humidity = [50.0] * 24
    precipitation = [0.0] * 24

    aggregated = AggregatedDTO(
        city="Berlin",
        country="DE",
        local_date="2026-01-01",
        time=hours,
        temperature=temperatures,
        humidity=humidity,
        precipitation=precipitation,
        sources=["a"],
        partial=False,
    )

    handler.get_aggregated_weather(
        request_id="r1",
        city="Berlin",
        country="DE",
        lat=1.0,
        lon=1.0,
        callback=view,
    )

    # WDPFacade liefert Ergebnisse
    handler.on_wdp_results_ready(
        request_id="r1",
        dto1=make_weather_dto(source="a", temp=10),
        dto2=None,
        dto3=None,
    )

    # Aggregator liefert aggregiertes Ergebnis
    handler.on_aggregated_result(
        request_id="r1",
        result=aggregated,
        error=None,
    )

    assert len(view.calls) == 1
    call = view.calls[0]
    assert call["request_id"] == "r1"
    assert call["error"] is None
    assert call["result"] == aggregated


def test_request_handler_overall_timeout():
    """
    Testet das globale Controller-Timeout:
    Wenn keine Ergebnisse kommen, muss die View 'timeout' erhalten.
    """
    handler = _make_handler(timeout=0.1)
    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="timeout",
        city="Paris",
        country="FR",
        lat=2.0,
        lon=2.0,
        callback=view,
    )

    time.sleep(0.15)

    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "timeout"


def test_request_handler_aggregator_exception():
    """
    Testet, dass eine Exception im Aggregator
    korrekt abgefangen und als 'unreachable' gemeldet wird.
    """
    tz = Mock()
    tz.timezone_from_latlon.return_value = "UTC"
    tz.local_date_iso.return_value = "2026-01-01"

    agg = Mock()
    agg.aggregate.side_effect = RuntimeError("boom")

    handler = RequestHandler(
        timezone_service=tz,
        wdp_facade=Mock(),
        aggregator=agg,
        controller_timeout_s=1.0,
    )

    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="err",
        city="Rome",
        country="IT",
        lat=3.0,
        lon=3.0,
        callback=view,
    )

    handler.on_wdp_results_ready(
        request_id="err",
        dto1=None,
        dto2=None,
        dto3=None,
    )

    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "unreachable"


def test_request_handler_single_response_guard():
    """
    Testet den Single-Response-Guard:
    Selbst wenn mehrere Ergebnisse eintreffen,
    darf die View nur einmal benachrichtigt werden.
    """
    handler = _make_handler()
    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="guard",
        city="Madrid",
        country="ES",
        lat=4.0,
        lon=4.0,
        callback=view,
    )

    handler.on_aggregated_result(
        request_id="guard",
        result=None,
        error="first",
    )

    handler.on_aggregated_result(
        request_id="guard",
        result=None,
        error="second",
    )

    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "first"


def test_request_handler_ignores_wdp_after_response():
    """
    Testet, dass WDP-Ergebnisse ignoriert werden,
    nachdem bereits eine Antwort an die View gesendet wurde.
    """
    handler = _make_handler()
    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="late",
        city="Vienna",
        country="AT",
        lat=5.0,
        lon=5.0,
        callback=view,
    )

    handler.on_aggregated_result(
        request_id="late",
        result=None,
        error="done",
    )

    handler.on_wdp_results_ready(
        request_id="late",
        dto1=None,
        dto2=None,
        dto3=None,
    )

    assert len(view.calls) == 1


def test_request_handler_state_cleanup():
    """
    Testet, dass der interne State nach Abschluss
    vollständig aus dem RequestHandler entfernt wird.
    """
    handler = _make_handler()
    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="cleanup",
        city="Oslo",
        country="NO",
        lat=6.0,
        lon=6.0,
        callback=view,
    )

    handler.on_aggregated_result(
        request_id="cleanup",
        result=None,
        error="x",
    )

    assert "cleanup" not in handler._states
