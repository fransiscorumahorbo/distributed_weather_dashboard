from __future__ import annotations

import threading
import time
from dataclasses import fields, is_dataclass
from typing import Any, Dict, Tuple, Optional

import pytest


# -----------------------------------------
# Helpers: build minimal AggregatedDTO safely
# -----------------------------------------

def _default_for_type(tp: Any) -> Any:
    """
    Erzeuge ein plausibles Default für typische DTO-Feldtypen.
    """
    origin = getattr(tp, "__origin__", None)
    args = getattr(tp, "__args__", ())

    # Optional[T]
    if origin is Optional or (origin is type(Optional[int]) and args):
        return None

    # List[str] / List[float]
    if origin is list or origin is list:
        if args and args[0] is str:
            return [""] * 24
        if args and args[0] is float:
            return [0.0] * 24
        return []

    if tp is str:
        return ""
    if tp is float:
        return 0.0
    if tp is int:
        return 0
    if tp is bool:
        return False

    return None


def make_aggregated(dto_cls: Any, **overrides: Any) -> Any:
    """
    Baut eine AggregatedDTO Instanz mit sinnvollen Defaults.
    """
    if not is_dataclass(dto_cls):
        raise TypeError("AggregatedDTO is expected to be a dataclass")

    kwargs: Dict[str, Any] = {}
    for f in fields(dto_cls):
        kwargs[f.name] = _default_for_type(f.type)

    kwargs.update(overrides)
    return dto_cls(**kwargs)


# -----------------------------------------
# Fixtures: import view module + fake filesystem
# -----------------------------------------

@pytest.fixture
def view_module():
    """
    Import der echten View aus deinem Projekt.
    Passe den Importpfad an, falls deine Datei anders liegt.
    """
    import importlib
    return importlib.import_module("src.application.view.view")


@pytest.fixture
def fake_view_fs(tmp_path, monkeypatch, view_module):
    """
    Legt eine fake View-Verzeichnisstruktur an:
      <base>/templates/*.html
      <base>/static/*.js/css
      <base>/data/worldcities.csv
    Und setzt view_module.__file__ so, dass View() genau diese Struktur nutzt.
    """
    base_dir = tmp_path / "view_pkg"
    templates = base_dir / "templates"
    static = base_dir / "static"
    data = base_dir / "data"

    templates.mkdir(parents=True)
    static.mkdir(parents=True)
    data.mkdir(parents=True)

    # Minimal-Templates mit eindeutigen Markern (für asserts)
    (templates / "index.html").write_text("INDEX_OK", encoding="utf-8")
    (templates / "result.html").write_text("RESULT_OK {{ data.city }} {{ data.country }}", encoding="utf-8")
    (templates / "error_generic.html").write_text("GENERIC {{ message }}", encoding="utf-8")
    (templates / "error_timeout.html").write_text("TIMEOUT {{ city }} {{ country }} {{ timeout_s }}", encoding="utf-8")
    (templates / "error_all_unreachable.html").write_text("ALL_UNREACHABLE {{ city }} {{ country }}", encoding="utf-8")

    # Static files
    (static / "script.js").write_text("// script\n", encoding="utf-8")
    (static / "result.js").write_text("// result\n", encoding="utf-8")
    (static / "style.css").write_text("body{background:#fff;}\n", encoding="utf-8")

    # CSV (so wie dein Code es erwartet: city,country,lat,lng)
    (data / "worldcities.csv").write_text(
        "city,country,lat,lng\n"
        "Hamburg,Germany,53.55,10.0\n"
        "Berlin,Germany,52.52,13.405\n",
        encoding="utf-8"
    )

    # view.py nutzt base_dir = dirname(__file__) -> also __file__ auf fake base setzen
    monkeypatch.setattr(view_module, "__file__", str(base_dir / "view.py"), raising=False)

    return {
        "base_dir": base_dir,
        "templates": templates,
        "static": static,
        "data": data,
    }


# -----------------------------------------
# Fake Controller implementations
# -----------------------------------------

class FakeControllerBase:
    def get_aggregated_weather(
        self,
        *,
        request_id: str,
        city: str,
        country: str,
        lat: float,
        lon: float,
        callback: Any,
    ) -> None:
        raise NotImplementedError


class FakeControllerSuccess(FakeControllerBase):
    def __init__(self, aggregated_obj: Any, delay_s: float = 0.0) -> None:
        self._dto = aggregated_obj
        self._delay_s = delay_s
        self.last_call: Optional[Tuple[str, str, str, float, float]] = None

    def get_aggregated_weather(self, *, request_id, city, country, lat, lon, callback) -> None:
        self.last_call = (request_id, city, country, lat, lon)

        def run():
            if self._delay_s:
                time.sleep(self._delay_s)
            callback.on_aggregated_weather_ready(
                request_id=request_id,
                result=self._dto,
                error=None,
            )

        threading.Thread(target=run, daemon=True).start()


class FakeControllerNoCallback(FakeControllerBase):
    def get_aggregated_weather(self, *, request_id, city, country, lat, lon, callback) -> None:
        # bewusst nichts -> View läuft in timeout
        return


class FakeControllerRaises(FakeControllerBase):
    def get_aggregated_weather(self, *, request_id, city, country, lat, lon, callback) -> None:
        raise RuntimeError("boom")


class FakeControllerError(FakeControllerBase):
    def __init__(self, error: str, delay_s: float = 0.0) -> None:
        self._error = error
        self._delay_s = delay_s

    def get_aggregated_weather(self, *, request_id, city, country, lat, lon, callback) -> None:
        def run():
            if self._delay_s:
                time.sleep(self._delay_s)
            callback.on_aggregated_weather_ready(
                request_id=request_id,
                result=None,
                error=self._error,
            )

        threading.Thread(target=run, daemon=True).start()


# -----------------------------------------
# Tests
# -----------------------------------------

def test_geo_index_built_on_start_and_lookup_works(view_module, fake_view_fs):
    # Controller egal – wir testen nur Index build + lookup
    controller = FakeControllerNoCallback()
    v = view_module.View(controller=controller, timeout_s=0.1)

    # existiert
    lat, lon = v._lookup_lat_lon("Hamburg", "Germany")
    assert abs(lat - 53.55) < 1e-6
    assert abs(lon - 10.0) < 1e-6

    # nicht existiert
    with pytest.raises(KeyError):
        v._lookup_lat_lon("NoCity", "Nowhere")


def test_getIndexBundle_reads_assets(view_module, fake_view_fs):
    controller = FakeControllerNoCallback()
    v = view_module.View(controller=controller, timeout_s=0.1)

    bundle = v.getIndexBundle()
    assert b"INDEX_OK" in bundle.index_html
    assert bundle.script_js.startswith(b"// script")
    assert bundle.result_js.startswith(b"// result")
    assert b"background" in bundle.style_css
    assert b"Hamburg" in bundle.worldcities_csv


def test_getAggregatedWeatherHtml_unknown_city_returns_400(view_module, fake_view_fs):
    controller = FakeControllerNoCallback()
    v = view_module.View(controller=controller, timeout_s=0.1)

    resp = v.getAggregatedWeatherHtml(request_id="r1", city="NoCity", country="Nowhere")
    assert resp.status_code == 400
    assert b"GENERIC" in resp.html
    assert b"Unknown city/country" in resp.html


def test_getAggregatedWeatherHtml_controller_start_exception_returns_500(view_module, fake_view_fs):
    controller = FakeControllerRaises()
    v = view_module.View(controller=controller, timeout_s=0.1)

    resp = v.getAggregatedWeatherHtml(request_id="r2", city="Hamburg", country="Germany")
    assert resp.status_code == 500
    assert b"GENERIC" in resp.html
    assert b"Controller start failed" in resp.html


def test_getAggregatedWeatherHtml_timeout_returns_504(view_module, fake_view_fs):
    controller = FakeControllerNoCallback()
    v = view_module.View(controller=controller, timeout_s=0.05)

    resp = v.getAggregatedWeatherHtml(request_id="r3", city="Hamburg", country="Germany")
    assert resp.status_code == 504
    assert b"TIMEOUT" in resp.html


def test_getAggregatedWeatherHtml_success_returns_200_and_renders_result(view_module, fake_view_fs):
    AggregatedDTO = view_module.AggregatedDTO  # kommt aus src.contracts.dto via view import
    dto = make_aggregated(AggregatedDTO, city="Hamburg", country="Germany")

    controller = FakeControllerSuccess(dto, delay_s=0.01)
    v = view_module.View(controller=controller, timeout_s=1.0)

    resp = v.getAggregatedWeatherHtml(request_id="r4", city="Hamburg", country="Germany")
    assert resp.status_code == 200
    assert b"RESULT_OK" in resp.html
    assert b"Hamburg" in resp.html

    # sicherstellen, dass lat/lon korrekt übergeben wurden
    assert controller.last_call is not None
    _, _, _, lat, lon = controller.last_call
    assert abs(lat - 53.55) < 1e-6
    assert abs(lon - 10.0) < 1e-6


def test_getAggregatedWeatherHtml_callback_error_unreachable_returns_503(view_module, fake_view_fs):
    controller = FakeControllerError(error="unreachable", delay_s=0.01)
    v = view_module.View(controller=controller, timeout_s=1.0)

    resp = v.getAggregatedWeatherHtml(request_id="r5", city="Hamburg", country="Germany")
    assert resp.status_code == 503
    assert b"ALL_UNREACHABLE" in resp.html


def test_getAggregatedWeatherHtml_callback_error_timeout_returns_504(view_module, fake_view_fs):
    controller = FakeControllerError(error="timeout", delay_s=0.01)
    v = view_module.View(controller=controller, timeout_s=1.0)

    resp = v.getAggregatedWeatherHtml(request_id="r6", city="Hamburg", country="Germany")
    assert resp.status_code == 504
    assert b"TIMEOUT" in resp.html


def test_getAggregatedWeatherHtml_callback_error_generic_returns_500(view_module, fake_view_fs):
    controller = FakeControllerError(error="something broke", delay_s=0.01)
    v = view_module.View(controller=controller, timeout_s=1.0)

    resp = v.getAggregatedWeatherHtml(request_id="r7", city="Hamburg", country="Germany")
    assert resp.status_code == 500
    assert b"GENERIC" in resp.html
    assert b"something broke" in resp.html


def test_callback_late_or_unknown_request_id_is_ignored(view_module, fake_view_fs):
    controller = FakeControllerNoCallback()
    v = view_module.View(controller=controller, timeout_s=0.1)

    # kein pending slot -> darf nicht crashen
    v.on_aggregated_weather_ready(request_id="does-not-exist", result=None, error=None)


# -----------------------------------------
# Optional: run this file directly
# -----------------------------------------
if __name__ == "__main__":
    import sys
    raise SystemExit(pytest.main(["-q", __file__]))