from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from src.contracts.dto import WeatherRequestDTO
from src.contracts.interfaces import IWDP
from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import RpcMessage, CallbackSpec

from src.application.wdp.stubs.wdp_rpc_client_stub import WDPRpcClientStub

log = logging.getLogger("WDPRpcSkeletonStub")


class WDPRpcSkeletonStub:
    """
    Application Skeleton Stub im WDP-Pod.

    Erwartet REQUESTs vom Caller:
      msg_type="REQUEST"
      correlation_id=<request_id>
      method="get_weather"
      args={
        "api_id": 1..3,
        "request": {
          "city": "...",
          "country": "...",
          "lat": ...,
          "lon": ...,
          "timezone": "...|None",
          "local_date": "YYYY-MM-DD"
        }
      }
      callback={ "host": "...", "port": 7001, "method": "on_weather_ready" }

    Rückgabe an Sender passiert NICHT als Response, sondern später über CALLBACK,
    und ACK wird vom Middleware-Skeleton direkt nach Empfang gesendet.
    """

    def __init__(
        self,
        wdp: IWDP,
        rpc_skeleton: Skeleton,
        rpc_client: ClientStub,
        *,
        request_method: str = "get_weather",
    ) -> None:
        self._wdp = wdp
        self._skel = rpc_skeleton
        self._client = rpc_client
        self._request_method = request_method

    def register(self) -> None:
        """
        Registriert die RPC-Methode(n) am lokalen Middleware-Skeleton.
        """

        def handle_get_weather(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            args = msg.args or {}

            # callback muss mitgeschickt werden, sonst kann WDP nicht zurückantworten
            cb_spec: Optional[CallbackSpec] = msg.callback
            if cb_spec is None:
                log.error("[%s] REQUEST missing callback spec -> cannot respond", request_id)
                return

            callback = WDPRpcClientStub(self._client, cb_spec)

            try:
                api_id = int(args.get("api_id", 0))

                # Request kann entweder in args["request"] liegen (empfohlen),
                # oder "flach" direkt in args (fallback).
                req_raw = args.get("request")
                if isinstance(req_raw, dict):
                    request = self._request_from_dict(req_raw)
                else:
                    request = self._request_from_dict(args)

                log.info("[%s] RX get_weather api_id=%s city=%s country=%s", request_id, api_id, request.city, request.country)

                # void/asynchron: Ergebnis kommt später über callback.on_weather_ready(...)
                self._wdp.get_weather(
                    request=request,
                    request_id=request_id,
                    api_id=api_id,
                    callback=callback,
                )

            except Exception as exc:
                log.exception("[%s] WDP RPC handler crashed: %s", request_id, exc)
                # best-effort: Fehler als Callback zurück
                try:
                    callback.on_weather_ready(
                        request_id=request_id,
                        api_id=int(args.get("api_id", 0) or 0),
                        result=None,
                        error=str(exc),
                    )
                except Exception:
                    log.exception("[%s] sending error callback failed", request_id)

        self._skel.register(self._request_method, handle_get_weather)
        log.info("[WDPRpcSkeletonStub] registered request method=%s", self._request_method)

    @staticmethod
    def _request_from_dict(d: Dict[str, Any]) -> WeatherRequestDTO:
        return WeatherRequestDTO(
            city=str(d.get("city", "")),
            country=str(d.get("country", "")),
            lat=float(d.get("lat", 0.0)),
            lon=float(d.get("lon", 0.0)),
            timezone=(str(d["timezone"]) if d.get("timezone") is not None else None),
            local_date=str(d.get("local_date", "")),
        )