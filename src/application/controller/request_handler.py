from __future__ import annotations

import logging
import threading
import time
from typing import Dict, Optional

from src.contracts.dto import WeatherDataDTO, AggregatedDTO, WeatherRequestDTO
from src.contracts.interfaces import (
    IRequestHandler,
    RequestHandlerCallback,
    IAggregator,
    AggregatorCallback,
)

from src.application.controller.internal_interfaces import IWDPFacade, WDPFacadeCallback
from src.application.controller.state import RequestState
from src.application.controller.timezone_service import TimezoneService

log = logging.getLogger("RequestHandler")


class RequestHandler(IRequestHandler, AggregatorCallback, WDPFacadeCallback):
    """
    - View -> Controller: IRequestHandler.get_aggregated_weather (async)
    - WDPFacade -> RequestHandler: WDPFacadeCallback.on_wdp_results_ready
    - Aggregator -> RequestHandler: AggregatorCallback.on_aggregated_result
    """

    def __init__(
        self,
        *,
        timezone_service: TimezoneService,
        wdp_facade: IWDPFacade,
        aggregator: IAggregator,
        controller_timeout_s: float = 4.5,
    ) -> None:
        self._tz = timezone_service
        self._wdp_facade = wdp_facade
        self._aggregator = aggregator
        self._controller_timeout_s = controller_timeout_s

        self._lock = threading.Lock()
        self._states: Dict[str, RequestState] = {}

    # View -> Controller
    def get_aggregated_weather(
        self,
        *,
        request_id: str,
        city: str,
        country: str,
        lat: float,
        lon: float,
        callback: RequestHandlerCallback,
    ) -> None:
        created_at = time.time()
        deadline_at = created_at + self._controller_timeout_s

        tz_name = self._tz.timezone_from_latlon(lat, lon)
        local_date = self._tz.local_date_iso(tz_name)

        request = WeatherRequestDTO(
            city=city,
            country=country,
            lat=lat,
            lon=lon,
            timezone=tz_name,
            local_date=local_date,
        )

        state = RequestState(
            request_id=request_id,
            view_callback=callback,
            created_at=created_at,
            deadline_at=deadline_at,
        )

        # übergreifender timeout timer
        t = threading.Timer(self._controller_timeout_s, self._on_overall_timeout, args=(request_id,))
        t.daemon = True
        state.timeout_timer = t
        t.start()

        with self._lock:
            self._states[request_id] = state

        log.info("[%s] RequestHandler accepted request tz=%s local_date=%s", request_id, tz_name, local_date)

        # start WDP workflow via facade (async)
        self._wdp_facade.get_all_weather(request_id=request_id, request=request, callback=self)

    # WDPFacade -> RequestHandler (internal callback)
    def on_wdp_results_ready(
        self,
        *,
        request_id: str,
        dto1: Optional[WeatherDataDTO],
        dto2: Optional[WeatherDataDTO],
        dto3: Optional[WeatherDataDTO],
    ) -> None:
        with self._lock:
            state = self._states.get(request_id)
            if state is None or state.responded or state.aggregation_started:
                return
            state.aggregation_started = True

        log.info("[%s] RequestHandler got WDP results -> call Aggregator", request_id)

        try:
            self._aggregator.aggregate(
                request_id=request_id,
                dto1=dto1,
                dto2=dto2,
                dto3=dto3,
                callback=self,
            )
        except Exception:
            log.exception("[%s] Aggregator invocation failed", request_id)
            self._respond_once(request_id=request_id, result=None, error="unreachable")

    # Aggregator -> RequestHandler (tier callback)
    def on_aggregated_result(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        log.info(
            "[%s] RequestHandler received aggregated result (has_result=%s error=%s)",
            request_id, result is not None, error
        )
        self._respond_once(request_id=request_id, result=result, error=error)

    # intern: overall timeout
    def _on_overall_timeout(self, request_id: str) -> None:
        log.info("[%s] RequestHandler overall timeout", request_id)
        self._respond_once(request_id=request_id, result=None, error="timeout")

    # intern: single-response guard + cleanup
    def _respond_once(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str],
    ) -> None:
        with self._lock:
            state = self._states.get(request_id)
            if state is None or state.responded:
                return
            state.responded = True

            if state.timeout_timer:
                state.timeout_timer.cancel()

            view_cb = state.view_callback
            self._states.pop(request_id, None)

        try:
            view_cb.on_aggregated_weather_ready(request_id=request_id, result=result, error=error)
        except Exception:
            log.exception("[%s] failed to callback View", request_id)