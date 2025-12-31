from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.rpc_protocol import RpcMessage, CallbackSpec
from src.contracts.dto import WeatherDataDTO, AggregatedDTO

from src.application.controller.request_handler import RequestHandler

log = logging.getLogger("ControllerRpcSkeletonStub")


class ControllerRpcSkeletonStub:
    """
    Controller-side RPC server stub.
    Receives:
      - REQUEST: get_aggregated_weather (from View)
      - CALLBACK: on_weather_ready (from WDP)
      - CALLBACK: on_aggregated_result (from Aggregator)
    """

    def __init__(
        self,
        *,
        request_handler: RequestHandler,
        rpc_skeleton: Skeleton,
        request_method: str = "get_aggregated_weather",
        wdp_callback_method: str = "on_weather_ready",
        agg_callback_method: str = "on_aggregated_result",
    ) -> None:
        self._handler = request_handler
        self._skel = rpc_skeleton
        self._request_method = request_method
        self._wdp_cb_method = wdp_callback_method
        self._agg_cb_method = agg_callback_method

    def register(self) -> None:
        # -------------------------
        # View -> Controller REQUEST
        # -------------------------
        def on_get_aggregated_weather(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            args: Dict[str, Any] = msg.args or {}

            cb: Optional[CallbackSpec] = msg.callback
            if cb is None:
                log.error("[%s] get_aggregated_weather: missing callback spec", request_id)
                return

            try:
                city = str(args["city"])
                country = str(args["country"])
                lat = float(args["lat"])
                lon = float(args["lon"])
            except Exception as e:
                log.exception("[%s] invalid args for get_aggregated_weather: %s", request_id, e)
                # no callback spec? we have cb, so respond with error
                self._handler.respond_direct_error(
                    request_id=request_id,
                    view_callback=cb,
                    error="invalid_request",
                )
                return

            log.info("[%s] RX get_aggregated_weather city=%s country=%s", request_id, city, country)
            self._handler.handle_request(
                request_id=request_id,
                city=city,
                country=country,
                lat=lat,
                lon=lon,
                view_callback=cb,
            )

        # -------------------------
        # WDP -> Controller CALLBACK
        # -------------------------
        def on_weather_ready(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            payload: Dict[str, Any] = msg.payload or {}

            api_id = payload.get("api_id")
            result_raw = payload.get("result")
            error = payload.get("error")

            result: Optional[WeatherDataDTO] = None
            if isinstance(result_raw, dict):
                try:
                    result = WeatherDataDTO(**result_raw)
                except Exception:
                    log.exception("[%s] cannot parse WeatherDataDTO from payload", request_id)

            try:
                api_id_int = int(api_id) if api_id is not None else -1
            except Exception:
                api_id_int = -1

            log.info("[%s] CALLBACK on_weather_ready api_id=%s has_result=%s error=%s",
                     request_id, api_id_int, result is not None, error)

            self._handler.on_weather_ready(
                request_id=request_id,
                api_id=api_id_int,
                result=result,
                error=str(error) if error is not None else None,
            )

        # ------------------------------
        # Aggregator -> Controller CALLBACK
        # ------------------------------
        def on_aggregated_result(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            payload: Dict[str, Any] = msg.payload or {}

            result_raw = payload.get("result")
            error = payload.get("error")

            result: Optional[AggregatedDTO] = None
            if isinstance(result_raw, dict):
                try:
                    result = AggregatedDTO(**result_raw)
                except Exception:
                    log.exception("[%s] cannot parse AggregatedDTO from payload", request_id)

            log.info("[%s] CALLBACK on_aggregated_result has_result=%s error=%s", request_id, result is not None, error)

            self._handler.on_aggregated_result(
                request_id=request_id,
                result=result,
                error=str(error) if error is not None else None,
            )

        self._skel.register(self._request_method, on_get_aggregated_weather)
        log.info("[ControllerRpcSkeletonStub] registered request=%s", self._request_method)

        self._skel.register(self._wdp_cb_method, on_weather_ready)
        log.info("[ControllerRpcSkeletonStub] registered callback=%s", self._wdp_cb_method)

        self._skel.register(self._agg_cb_method, on_aggregated_result)
        log.info("[ControllerRpcSkeletonStub] registered callback=%s", self._agg_cb_method)