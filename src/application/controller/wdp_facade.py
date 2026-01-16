from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from typing import Dict, Optional

from src.contracts.dto import WeatherRequestDTO, WeatherDataDTO
from src.contracts.interfaces import IWDP, WDPCallback

from src.application.controller.internal_interfaces import IWDPFacade, IWDPFacadeCallback

log = logging.getLogger("WDPFacade")


@dataclass
class _BufferState:
    request_id: str
    callback: IWDPFacadeCallback
    results: Dict[int, Optional[WeatherDataDTO]] = field(default_factory=dict)
    errors: Dict[int, Optional[str]] = field(default_factory=dict)
    completed: bool = False
    timer: Optional[threading.Timer] = None


class WDPFacade(IWDPFacade, WDPCallback):
    """
    WDPFacade:
    - Fan-out: startet 3x IWDP.get_weather (api_id 1..3)
    - Callback-Ziel für WDP: implements IWDPCallback.on_weather_ready
    - Sammelt Ergebnisse in Buffer pro request_id
    - Bei allen 3 Ergebnissen ODER collect-timeout: 1x Callback an RequestHandler
    """

    def __init__(self, *, wdp: IWDP, collect_timeout_s: float = 3.0) -> None:
        self._wdp = wdp
        self._collect_timeout_s = collect_timeout_s

        self._lock = threading.Lock()
        self._buffers: Dict[str, _BufferState] = {}

    # RequestHandler -> WDPFacade
    def get_all_weather(
        self,
        *,
        request_id: str,
        request: WeatherRequestDTO,
        callback: IWDPFacadeCallback,
    ) -> None:
        buf = _BufferState(request_id=request_id, callback=callback)

        t = threading.Timer(self._collect_timeout_s, self._on_collect_timeout, args=(request_id,))
        t.daemon = True
        buf.timer = t

        with self._lock:
            self._buffers[request_id] = buf

        t.start()

        for api_id in (1, 2, 3):
            try:
                # callback=self -> WDP callbacks landen im WDPFacade.on_weather_ready
                self._wdp.get_weather(request=request, request_id=request_id, api_id=api_id, callback=self)
            except Exception:
                log.exception("[%s] WDP invoke failed api_id=%d", request_id, api_id)
                # mark as failed so we can still complete
                self.on_weather_ready(request_id=request_id, api_id=api_id, result=None, error="internal")

    # WDP -> WDPFacade callback
    def on_weather_ready(
        self,
        *,
        request_id: str,
        api_id: int,
        result: Optional[WeatherDataDTO],
        error: Optional[str] = None,
    ) -> None:
        with self._lock:
            buf = self._buffers.get(request_id)
            if buf is None or buf.completed:
                return

            buf.results[api_id] = result
            buf.errors[api_id] = error

            got_all = all(k in buf.results for k in (1, 2, 3))
            if not got_all:
                return

            # Erfolgreich gesammelt -> cancel timeout timer
            buf.completed = True
            if buf.timer:
                buf.timer.cancel()

            dto1 = buf.results.get(1)
            dto2 = buf.results.get(2)
            dto3 = buf.results.get(3)
            cb = buf.callback

            self._buffers.pop(request_id, None)

        log.info("[%s] WDPFacade collected all provider results -> callback RequestHandler", request_id)
        cb.on_wdp_results_ready(request_id=request_id, dto1=dto1, dto2=dto2, dto3=dto3)

    def _on_collect_timeout(self, request_id: str) -> None:
        with self._lock:
            buf = self._buffers.get(request_id)
            if buf is None or buf.completed:
                return

            buf.completed = True

            dto1 = buf.results.get(1)
            dto2 = buf.results.get(2)
            dto3 = buf.results.get(3)
            cb = buf.callback

            self._buffers.pop(request_id, None)

        log.info("[%s] WDPFacade collect-timeout -> callback RequestHandler (partial)", request_id)
        cb.on_wdp_results_ready(request_id=request_id, dto1=dto1, dto2=dto2, dto3=dto3)