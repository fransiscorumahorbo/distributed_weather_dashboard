import time
import pytest
from unittest.mock import Mock, patch, MagicMock
from zoneinfo import ZoneInfoNotFoundError

# Importe der zu testenden Klassen
from src.application.controller.request_handler import RequestHandler
from src.application.controller.state import RequestState
from src.application.controller.timezone_service import TimezoneService
from src.application.controller.wdp_facade import WDPFacade
from src.contracts.dto import (
    WeatherRequestDTO,
    WeatherDataDTO,
    AggregatedDTO,
)

# ============================================================
# Helper: Dummy View Callback
# ============================================================

class DummyViewCallback:
    """Simuliert die View-Schicht, um Rückrufe des Controllers zu empfangen."""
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
    cb = Mock()
    now = time.time()

    state = RequestState(
        request_id="r1",
        view_callback=cb,
        created_at=now,
        deadline_at=now + 5,
    )

    assert state.request_id == "r1"
    assert state.view_callback == cb
    assert state.aggregation_started is False
    assert state.responded is False
    assert state.timeout_timer is None


# ============================================================
# timezone_service.py tests
# ============================================================

def test_timezone_fallback_without_timezonefinder():
    """Testet den Fallback auf UTC, wenn die Bibliothek timezonefinder fehlt."""
    with patch("builtins.__import__", side_effect=lambda name, *args, **kwargs:
               exec('raise ImportError') if name == 'timezonefinder' else __import__(name, *args, **kwargs)):
        tz = TimezoneService()
        assert tz.timezone_from_latlon(0.0, 0.0) == "UTC"

def test_timezonefinder_returns_none():
    """Testet den Fallback, wenn timezonefinder keine Zeitzone für Koordinaten findet."""
    tz = TimezoneService()
    tz._tf = Mock()
    tz._tf.timezone_at.return_value = None
    assert tz.timezone_from_latlon(10.0, 10.0) == "UTC"

def test_timezonefinder_exception():
    """Testet den Fallback bei einem Absturz der timezonefinder Bibliothek."""
    tz = TimezoneService()
    tz._tf = Mock()
    tz._tf.timezone_at.side_effect = RuntimeError("boom")
    assert tz.timezone_from_latlon(10.0, 10.0) == "UTC"

@patch("src.application.controller.timezone_service.ZoneInfo")
def test_local_date_valid_timezone(mock_zi):
    """Testet die Datumsermittlung bei einer gültigen Zeitzone (gemockt)."""
    mock_zi.return_value = MagicMock()
    tz = TimezoneService()
    date = tz.local_date_iso("UTC")
    assert isinstance(date, str)
    assert len(date) == 10
    mock_zi.assert_called_with("UTC")

@patch("src.application.controller.timezone_service.ZoneInfo")
def test_local_date_invalid_timezone_fallback(mock_zi):
    """Testet den Fallback auf UTC bei einer ungültigen Zeitzonen-ID."""
    # Simuliert: 1. Aufruf Fehler, 2. Aufruf (Fallback) Erfolg
    mock_zi.side_effect = [ZoneInfoNotFoundError("Invalid"), MagicMock()]
    tz = TimezoneService()
    date = tz.local_date_iso("INVALID/TZ")
    assert mock_zi.call_count == 2
    assert mock_zi.call_args_list[1][0][0] == "UTC"
    assert isinstance(date, str)


# ============================================================
# wdp_facade.py tests
# ============================================================

def test_wdp_facade_collects_all_results():
    """Testet, ob die Facade wartet, bis alle 3 Provider geantwortet haben."""
    wdp = Mock()
    cb = Mock()
    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.5)

    req = WeatherRequestDTO("Berlin", "DE", 1.0, 1.0, "UTC", "2026-01-01")
    facade.get_all_weather(request_id="r1", request=req, callback=cb)

    test_dto = WeatherDataDTO(
        city="Berlin", country="DE", source="test",
        time=["12:00"] * 24, temperature=[20.0] * 24,
        humidity=[50.0] * 24, precipitation=[0.0] * 24,
        local_date="2026-01-01"
    )

    for api_id in (1, 2, 3):
        facade.on_weather_ready(request_id="r1", api_id=api_id, result=test_dto, error=None)

    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_collect_timeout_partial_results():
    """Testet, ob die Facade nach einem Timeout auch unvollständige Ergebnisse liefert."""
    wdp = Mock()
    cb = Mock()
    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.05)
    req = WeatherRequestDTO("Paris", "FR", 2.0, 2.0, "UTC", "2026-01-01")

    facade.get_all_weather(request_id="timeout", request=req, callback=cb)
    time.sleep(0.1)
    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_wdp_exception_handled():
    """Testet das Fehlerhandling, wenn das WDP-System eine Exception wirft."""
    wdp = Mock()
    wdp.get_weather.side_effect = RuntimeError("fail")
    cb = Mock()
    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.05)
    req = WeatherRequestDTO("Rome", "IT", 3.0, 3.0, "UTC", "2026-01-01")

    facade.get_all_weather(request_id="err", request=req, callback=cb)
    time.sleep(0.1)
    cb.on_wdp_results_ready.assert_called_once()


def test_wdp_facade_ignores_late_callbacks():
    """Testet, ob verspätete Antworten nach dem Schließen des Requests ignoriert werden."""
    wdp = Mock()
    cb = Mock()
    facade = WDPFacade(wdp=wdp, collect_timeout_s=0.5)
    req = WeatherRequestDTO("Vienna", "AT", 4.0, 4.0, "UTC", "2026-01-01")

    facade.get_all_weather(request_id="late", request=req, callback=cb)
    for i in (1, 2, 3):
        facade.on_weather_ready(request_id="late", api_id=i, result=None, error=None)

    # Verspäteter Callback
    facade.on_weather_ready(request_id="late", api_id=1, result=None, error=None)
    assert cb.on_wdp_results_ready.call_count == 1


# ============================================================
# request_handler.py tests
# ============================================================

def _make_handler(timeout=0.2):
    """Hilfsfunktion zum Erstellen eines RequestHandlers mit Mocks."""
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
    """Testet den erfolgreichen Standard-Durchlauf einer Anfrage."""
    handler = _make_handler()
    view = DummyViewCallback()

    handler.get_aggregated_weather(
        request_id="r1", city="Berlin", country="DE", lat=1.0, lon=1.0, callback=view
    )

    # Provider antworten
    handler.on_wdp_results_ready(
        request_id="r1",
        dto1=WeatherDataDTO("Berlin", "DE", "a", [], [], [], [], "2026-01-01"),
        dto2=None, dto3=None
    )

    # Aggregator antwortet
    res = AggregatedDTO("Berlin", "DE", "2026-01-01", [], [], [], [], ["a"], True)
    handler.on_aggregated_result(request_id="r1", result=res, error=None)

    assert len(view.calls) == 1
    assert view.calls[0]["error"] is None
    assert view.calls[0]["result"] == res

def test_request_handler_overall_timeout():
    """Testet den globalen Timeout-Schutz des Controllers."""
    handler = _make_handler(timeout=0.05)
    view = DummyViewCallback()
    handler.get_aggregated_weather(
        request_id="timeout", city="X", country="Y", lat=0, lon=0, callback=view
    )
    time.sleep(0.1)
    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "timeout"

def test_request_handler_aggregator_exception():
    """Testet das Abfangen von Exceptions im Aggregator-Service."""
    tz = Mock()
    tz.timezone_from_latlon.return_value = "UTC"
    tz.local_date_iso.return_value = "2026-01-01"
    agg = Mock()
    agg.aggregate.side_effect = Exception("Internal Aggregator Crash")

    handler = RequestHandler(
        timezone_service=tz, wdp_facade=Mock(), aggregator=agg, controller_timeout_s=1.0
    )
    view = DummyViewCallback()
    handler.get_aggregated_weather(
        request_id="err", city="Rome", country="IT", lat=3.0, lon=3.0, callback=view
    )

    # Triggert den Aggregator
    handler.on_wdp_results_ready(request_id="err", dto1=None, dto2=None, dto3=None)

    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "unreachable"

def test_request_handler_single_response_guard():
    """Stellt sicher, dass die View pro Request-ID nur genau einmal benachrichtigt wird."""
    handler = _make_handler()
    view = DummyViewCallback()
    handler.get_aggregated_weather(
        request_id="guard", city="X", country="Y", lat=0, lon=0, callback=view
    )
    # Mehrfache Antwortversuche
    handler.on_aggregated_result(request_id="guard", result=None, error="first")
    handler.on_aggregated_result(request_id="guard", result=None, error="second")

    assert len(view.calls) == 1
    assert view.calls[0]["error"] == "first"

def test_request_handler_state_cleanup():
    """Überprüft, ob beendete Requests aus dem internen Speicher gelöscht werden."""
    handler = _make_handler()
    view = DummyViewCallback()
    handler.get_aggregated_weather(
        request_id="cleanup", city="X", country="Y", lat=0, lon=0, callback=view
    )
    handler.on_aggregated_result(request_id="cleanup", result=None, error="done")
    assert "cleanup" not in handler._states
