from __future__ import annotations

import time
import pytest
import requests

from src.middleware.http_mw.circuit_breaker import CircuitBreaker, CircuitBreakerConfig, CircuitOpenError


RUN_NFA = __import__("os").getenv("RUN_NFA", "0").strip() == "1"


def test_nfa_03_circuit_breaker_retries_3_then_opens_60s(monkeypatch) -> None:
    if not RUN_NFA:
        pytest.skip("NFA tests are disabled. Run with RUN_NFA=1")

    # sleep ausknipsen, damit Test schnell ist
    monkeypatch.setattr(time, "sleep", lambda _s: None)

    cfg = CircuitBreakerConfig(
        max_retries=3,
        base_backoff_s=0.01,     # egal, sleep ist gemonkeypatched
        failure_threshold=1,     # nach einem "gesamt-fehlschlag" sofort öffnen
        open_seconds=60,
    )
    cb = CircuitBreaker(cfg)

    def always_fail():
        raise requests.Timeout("fail")

    # 1) Call: retried 3x -> RuntimeError
    with pytest.raises(RuntimeError):
        cb.execute(request_id="nfa3-1", key="X", http_call=always_fail)

    # 2) direkt danach: Circuit sollte offen sein -> fail-fast
    with pytest.raises(CircuitOpenError):
        cb.execute(request_id="nfa3-2", key="X", http_call=always_fail)