from __future__ import annotations

import logging
import threading
import time
from typing import Optional, Dict, Tuple

from src.contracts.dto import WeatherRequestDTO, WeatherDataDTO, AggregatedDTO
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

from src.application.controller.state import RequestState
from src.application.controller.timezone_service import TimezoneService
from src.application.controller.wdp_facade import WDPFacade
from src.application.controller.stubs.aggregator_rpc_client_stub import AggregatorRpcClientStub
from src.application.controller.stubs.view_callback_client_stub import (ViewCallbackRpcClientStub)

log = logging.getLogger("RequestHandler")


class RequestHandler:
    """
    Controller core orchestration:
      View REQUEST -> WDP fan-out -> Aggregator -> View CALLBACK
    """

    def __init__(
        self,
        *,
        rpc_client: ClientStub,
        timezone_service: TimezoneService,
        wdp_facade: WDPFacade,
        agg_access: AggregatorRpcClientStub,
        callback_to_controller_for_aggregator: CallbackSpec,
        controller_timeout_s: float = 4.5,
        wdp_collect_timeout_s: float = 3.0,
    ) -> None:
        self._rpc = rpc_client
        self._tz = timezone_service
        self._wdp = wdp_facade
        self._agg = agg_access
        self._agg_cb = callback_to_controller_for_aggregator

        self._controller_timeout_s = controller_timeout_s
        self._wdp_collect_timeout_s = wdp_collect_timeout_s

        self._lock = threading.Lock()
        self._states: Dict[str, RequestState] = {}

    # ------------------------------------------------------------
    # Entry point called from ControllerRpcSkeletonStub
    # ------------------------------------------------------------
    def handle_request(
        self,
        *,
        request_id: str,
        city: str,
        country: str,
        lat: float,
        lon: float,
        view_callback: CallbackSpec,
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
            view_callback=view_callback,
            request=request,
            created_at=created_at,
            deadline_at=deadline_at,
        )

        with self._lock:
            self._states[request_id] = state

        # timers:
        # 1) when to stop waiting for WDP and start aggregation with what we have
        threading.Timer(self._wdp_collect_timeout_s, self._collect_timeout, args=(request_id,)).start()
        # 2) overall deadline -> timeout to view
        threading.Timer(self._controller_timeout_s, self._overall_timeout, args=(request_id,)).start()

        log.info("[%s] handle_request tz=%s local_date=%s", request_id, tz_name, local_date)

        # fan-out to WDP (async callbacks back to controller)
        self._wdp.fetch_all(request_id=request_id, request=request)

    # ------------------------------------------------------------
    # WDP callback
    # ------------------------------------------------------------
    def on_weather_ready(
        self,
        *,
        request_id: str,
        api_id: int,
        result: Optional[WeatherDataDTO],
        error: Optional[str],
    ) -> None:
        with self._lock:
            state = self._states.get(request_id)
            if state is None or state.responded:
                return

            state.wdp_results[api_id] = result
            state.wdp_errors[api_id] = error

            got_all = all(k in state.wdp_results for k in (1, 2, 3))
            should_start = got_all and not state.aggregation_started

        if should_start:
            log.info("[%s] all WDP callbacks received -> start aggregation", request_id)
            self._start_aggregation_if_needed(request_id=request_id)

    # ------------------------------------------------------------
    # Aggregator callback
    # ------------------------------------------------------------
    def on_aggregated_result(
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
            view_cb = state.view_callback
            # cleanup
            self._states.pop(request_id, None)

        # forward to view
        ViewCallbackRpcClientStub(self._rpc, view_cb).on_aggregated_weather_ready(
            request_id=request_id,
            result=result,
            error=error,
        )

    # ------------------------------------------------------------
    # Used by RPC skeleton for immediate request validation errors
    # ------------------------------------------------------------
    def respond_direct_error(self, *, request_id: str, view_callback: CallbackSpec, error: str) -> None:
        ViewCallbackRpcClientStub(self._rpc, view_callback).on_aggregated_weather_ready(
            request_id=request_id,
            result=None,
            error=error,
        )

    # ------------------------------------------------------------
    # Timers
    # ------------------------------------------------------------
    def _collect_timeout(self, request_id: str) -> None:
        # start aggregation with what we have (even if not all providers responded)
        self._start_aggregation_if_needed(request_id=request_id)

    def _overall_timeout(self, request_id: str) -> None:
        with self._lock:
            state = self._states.get(request_id)
            if state is None or state.responded:
                return
            state.responded = True
            view_cb = state.view_callback
            self._states.pop(request_id, None)

        log.info("[%s] overall timeout -> callback timeout", request_id)
        ViewCallbackRpcClientStub(self._rpc, view_cb).on_aggregated_weather_ready(
            request_id=request_id,
            result=None,
            error="timeout",
        )

    # ------------------------------------------------------------
    # Internal: call aggregator once (idempotent)
    # ------------------------------------------------------------
    def _start_aggregation_if_needed(self, *, request_id: str) -> None:
        with self._lock:
            state = self._states.get(request_id)
            if state is None or state.responded or state.aggregation_started:
                return

            state.aggregation_started = True

            dto1 = state.wdp_results.get(1)
            dto2 = state.wdp_results.get(2)
            dto3 = state.wdp_results.get(3)

        # call aggregator (async callback back to controller)
        try:
            self._agg.aggregate(
                request_id=request_id,
                dto1=dto1,
                dto2=dto2,
                dto3=dto3,
                callback_to_controller=self._agg_cb,
            )
        except Exception:
            log.exception("[%s] failed to invoke aggregator", request_id)
            # fallback: respond error (view will show generic)
            with self._lock:
                state2 = self._states.get(request_id)
                if state2 is None or state2.responded:
                    return
                state2.responded = True
                view_cb = state2.view_callback
                self._states.pop(request_id, None)

            ViewCallbackRpcClientStub(self._rpc, view_cb).on_aggregated_weather_ready(
                request_id=request_id,
                result=None,
                error="unreachable",
            )