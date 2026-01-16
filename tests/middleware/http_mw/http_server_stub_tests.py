from __future__ import annotations

import os
import sys
import unittest
from typing import Optional, Dict, Any

# Make "src/..." imports work when running this file directly from repo root
HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))  # adjust if your tests live elsewhere
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.middleware.http_mw.http_server_stub import HttpServerStub, AssetBundle, HtmlResponse  # noqa: E402


def _make_assets_csv_bytes() -> bytes:
    # worldcities.csv needs columns: city,country,lat,lng
    # keep it tiny for tests
    csv_text = (
        "city,country,lat,lng\n"
        "Hamburg,Germany,53.5507,9.9930\n"
        "Hamm,Germany,51.6739,7.8160\n"
        "Paris,France,48.8566,2.3522\n"
    )
    return csv_text.encode("utf-8")


class HttpServerStubTests(unittest.TestCase):
    def setUp(self) -> None:
        # Ensure predictable env config (constructor reads these)
        os.environ["HTTP_HOST"] = "127.0.0.1"
        os.environ["HTTP_PORT"] = "5001"

        self.stub = HttpServerStub()

        self.assets_call_count = 0
        self.weather_call_count = 0
        self.last_weather_args: Optional[tuple] = None
        self.last_weather_kwargs: Optional[Dict[str, Any]] = None

        self.assets = AssetBundle(
            index_html=b"<html><head></head><body>INDEX</body></html>",
            script_js=b"console.log('script');",
            style_css=b"body{background:#fff;}",
            worldcities_csv=_make_assets_csv_bytes(),
            result_js=b"console.log('result');",
        )

        def getIndexBundle():
            self.assets_call_count += 1
            return self.assets

        def getAggregatedWeatherHtml(request_id: str, city: str, country: str) -> HtmlResponse:
            self.weather_call_count += 1
            self.last_weather_args = (request_id, city, country)
            # include request_id in html so we can assert it traveled through
            html = f"<html><body>RID={request_id}; {city},{country}</body></html>".encode("utf-8")
            return HtmlResponse(status_code=200, html=html)

        # Register view methods (what your View would do at startup)
        self.stub.register("getIndexBundle", getIndexBundle)
        self.stub.register("getAggregatedWeatherHtml", getAggregatedWeatherHtml)

        # Flask test client
        self.client = self.stub._app.test_client()  # ok for tests

    # -------------------------
    # Static assets
    # -------------------------

    def test_index_returns_index_html_and_caches_assets(self) -> None:
        r1 = self.client.get("/")
        self.assertEqual(r1.status_code, 200)
        self.assertIn(b"INDEX", r1.data)
        self.assertEqual(self.assets_call_count, 1)

        # second request should not call getIndexBundle again (cached)
        r2 = self.client.get("/")
        self.assertEqual(r2.status_code, 200)
        self.assertEqual(self.assets_call_count, 1)

    def test_script_js_route(self) -> None:
        r = self.client.get("/static/script.js")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"console.log", r.data)
        self.assertEqual(self.assets_call_count, 1)

    def test_style_css_route(self) -> None:
        r = self.client.get("/static/style.css")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"body", r.data)
        self.assertEqual(self.assets_call_count, 1)

    def test_result_js_route(self) -> None:
        r = self.client.get("/static/result.js")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"console.log('result')", r.data)

    # -------------------------
    # Autocomplete
    # -------------------------

    def test_autocomplete_requires_min_2_chars(self) -> None:
        r = self.client.get("/autocomplete?q=h")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json, [])

    def test_autocomplete_returns_matches(self) -> None:
        r = self.client.get("/autocomplete?q=ham")
        self.assertEqual(r.status_code, 200)
        self.assertIsInstance(r.json, list)
        # should match Hamburg and Hamm (both contain "ham")
        cities = [x["city"] for x in r.json]
        self.assertIn("Hamburg", cities)
        self.assertIn("Hamm", cities)

    # -------------------------
    # Weather
    # -------------------------

    def test_weather_missing_params_returns_400(self) -> None:
        r = self.client.get("/weather?city=Hamburg")
        self.assertEqual(r.status_code, 400)

    def test_weather_calls_view_and_returns_html(self) -> None:
        # Make request_id deterministic for this test
        self.stub._new_request_id = lambda: "TEST-RID-123"  # type: ignore

        r = self.client.get("/weather?city=Hamburg&country=Germany")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b"RID=TEST-RID-123", r.data)
        self.assertEqual(self.weather_call_count, 1)
        self.assertEqual(self.last_weather_args, ("TEST-RID-123", "Hamburg", "Germany"))

    # -------------------------
    # Negative case: not registered method
    # -------------------------

    def test_missing_registry_method_leads_to_500(self) -> None:
        stub2 = HttpServerStub()
        client2 = stub2._app.test_client()
        # No registration -> "/" triggers KeyError -> Flask returns 500
        r = client2.get("/")
        self.assertEqual(r.status_code, 500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
