from __future__ import annotations

import os
import time
import math
from dataclasses import dataclass
from typing import List, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

import pytest
import requests


# ------------------------------------------------------------
# Gating: diese Tests laufen nur, wenn RUN_NFA=1 gesetzt ist
# ------------------------------------------------------------
RUN_NFA = os.getenv("RUN_NFA", "0").strip() == "1"


def _require_nfa() -> None:
    if not RUN_NFA:
        pytest.skip("NFA tests are disabled. Run with RUN_NFA=1")


# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------
def p95(values: List[float]) -> float:
    if not values:
        return float("nan")
    s = sorted(values)
    # nearest-rank
    k = max(0, min(len(s) - 1, math.ceil(0.95 * len(s)) - 1))
    return s[k]


def _base_url() -> str:
    return os.getenv("NFA_BASE_URL", "http://127.0.0.1:5001").rstrip("/")


def _city_country() -> Tuple[str, str]:
    city = os.getenv("NFA_CITY", "Hamburg")
    country = os.getenv("NFA_COUNTRY", "Germany")
    return city, country


def _weather_url() -> str:
    city, country = _city_country()
    return f"{_base_url()}/weather?city={city}&country={country}"


def _do_request(timeout_s: float) -> Tuple[bool, float, int]:
    """
    Returns: (ok, duration_s, status_code)
    ok: True wenn HTTP 200, sonst False
    """
    url = _weather_url()
    t0 = time.perf_counter()
    try:
        r = requests.get(url, timeout=timeout_s)
        dt = time.perf_counter() - t0
        return (r.status_code == 200, dt, r.status_code)
    except Exception:
        dt = time.perf_counter() - t0
        return (False, dt, 0)


# ------------------------------------------------------------
# NFA-05: Cache-Hit-Rate >= 70% (TTL=60s) bei Wiederholungen
# Log-basiert: zählt "CACHE HIT" / "CACHE MISS" in .logs/wdp*.log
# ------------------------------------------------------------
@dataclass
class _LogCursor:
    path: str
    offset: int


def _log_cursors() -> List[_LogCursor]:
    log_dir = os.getenv("NFA_WDP_LOG_DIR", ".logs")
    paths = [
        os.path.join(log_dir, "wdp1.log"),
        os.path.join(log_dir, "wdp2.log"),
        os.path.join(log_dir, "wdp3.log"),
    ]
    cursors: List[_LogCursor] = []
    for p in paths:
        if os.path.exists(p):
            cursors.append(_LogCursor(path=p, offset=os.path.getsize(p)))
    return cursors


def _read_new_lines(cursor: _LogCursor) -> str:
    try:
        with open(cursor.path, "r", encoding="utf-8", errors="ignore") as f:
            f.seek(cursor.offset)
            return f.read()
    except Exception:
        return ""


def test_nfa_05_cache_hit_rate_at_least_70_percent() -> None:
    _require_nfa()

    # Anzahl Requests für Cache-Profil
    warmup = int(os.getenv("NFA_CACHE_WARMUP", "3"))       # erstmal Cache füllen
    repeats = int(os.getenv("NFA_CACHE_REPEATS", "20"))    # dann Wiederholungen
    timeout_s = float(os.getenv("NFA_TIMEOUT_S", "15.0"))

    try:
        requests.get(_base_url() + "/", timeout=2.0)
    except Exception:
        pytest.skip("System not reachable at NFA_BASE_URL. Start your system first.")

    # Wir messen nur neue Logzeilen, um alte Runs nicht mitzuzählen
    cursors = _log_cursors()
    if not cursors:
        pytest.skip("No WDP logs found. Set NFA_WDP_LOG_DIR or run with your start.sh that writes .logs/wdp*.log")

    # warmup: Cache befüllen
    for _ in range(warmup):
        ok, _dt, _code = _do_request(timeout_s)
        assert ok, "Warmup request failed (need stable system before cache test)"

    # repeats: innerhalb TTL wiederholen
    for _ in range(repeats):
        ok, _dt, _code = _do_request(timeout_s)
        assert ok, "Repeated request failed"

    # Logs auswerten
    hit = 0
    miss = 0
    for c in cursors:
        txt = _read_new_lines(c)
        # passt zu deinem InMemoryTTLCache-Logging:
        hit += txt.count("CACHE HIT")
        miss += txt.count("CACHE MISS")

    total = hit + miss
    assert total > 0, "No CACHE HIT/MISS lines found in WDP logs (check logging config / paths)"
    hit_rate = hit / total

    assert hit_rate >= 0.70, f"Cache hit rate {hit_rate:.2%} < 70% (hits={hit}, misses={miss})"