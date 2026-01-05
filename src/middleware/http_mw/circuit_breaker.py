from __future__ import annotations
from dataclasses import dataclass
from typing import Callable, Optional, Dict
import time
import logging
import requests


class CircuitOpenError(RuntimeError):
    pass


@dataclass
class CircuitBreakerConfig:
    max_retries: int = 3
    base_backoff_s: float = 1.0
    failure_threshold: int = 5   # nach 5 failed-calls -> OPEN
    open_seconds: int = 60       # OPEN für 60s


@dataclass
class CircuitState:
    state: str = "CLOSED"        # "CLOSED" | "OPEN"
    failures: int = 0
    open_until: float = 0.0


class CircuitBreaker:
    """
    Ein CircuitBreaker-Objekt, aber mit getrennten Zuständen pro Provider/API.
    - key kann provider-name oder provider-id sein (muss hashable sein).
    """

    def __init__(self, cfg: Optional[CircuitBreakerConfig] = None) -> None:
        self.cfg = cfg or CircuitBreakerConfig()
        self._log = logging.getLogger("CircuitBreaker")
        self._states: Dict[str, CircuitState] = {}

    def _get_state(self, key: str) -> CircuitState:
        if key not in self._states:
            self._states[key] = CircuitState()
        return self._states[key]

    def execute(
        self,
        request_id: str,
        key: str,  # z.B. "Open-Meteo" / "Bright Sky" / "WeatherAPI.com"
        http_call: Callable[[], requests.Response],
    ) -> requests.Response:
        st = self._get_state(key)
        now = time.time()

        # ---- OPEN -> fail fast (bis cool-down vorbei) ----
        if st.state == "OPEN":
            if now < st.open_until:
                self._log.warning("[%s] CB[%s] OPEN -> block until %.0f", request_id, key, st.open_until)
                raise CircuitOpenError(f"Circuit OPEN for {key}")

            # cool-down vorbei => schließen & reset
            st.state = "CLOSED"
            st.failures = 0
            st.open_until = 0.0
            self._log.info("[%s] CB[%s] cooldown over -> CLOSED", request_id, key)

        last_exc: Optional[Exception] = None

        # ---- Retry Loop ----
        for attempt in range(self.cfg.max_retries):
            try:
                self._log.debug("[%s] CB[%s] try %d/%d", request_id, key, attempt + 1, self.cfg.max_retries)
                resp = http_call()

                if resp.status_code == 429:
                    # rate limit -> NICHT retryen/backoffen, sofort durchreichen
                    raise requests.HTTPError("HTTP 429", response=resp)

                if resp.status_code >= 400:
                    raise requests.HTTPError(f"HTTP {resp.status_code}", response=resp)

                # Erfolg => reset failures für diese API
                st.failures = 0
                return resp


            except Exception as exc:

                last_exc = exc

                self._log.warning("[%s] CB[%s] error attempt %d: %s", request_id, key, attempt + 1, exc)

                if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:

                    if exc.response.status_code == 429:
                        self._log.warning("[%s] CB[%s] rate-limited (429) -> no retry", request_id, key)

                        raise

                if attempt < self.cfg.max_retries - 1:
                    backoff = self.cfg.base_backoff_s * (2 ** attempt)

                    self._log.debug("[%s] CB[%s] backoff %.2fs", request_id, key, backoff)

                    time.sleep(backoff)

        # ---- nach max_retries => 1 failed-call für diese API ----
        st.failures += 1
        self._log.error("[%s] CB[%s] failed-call after retries. failures=%d/%d",
                        request_id, key, st.failures, self.cfg.failure_threshold)

        # ---- Threshold erreicht => OPEN ----
        if st.failures >= self.cfg.failure_threshold:
            st.state = "OPEN"
            st.open_until = time.time() + self.cfg.open_seconds
            self._log.error("[%s] CB[%s] -> OPEN for %ds", request_id, key, self.cfg.open_seconds)

        raise RuntimeError(f"HTTP call failed for {key}") from last_exc