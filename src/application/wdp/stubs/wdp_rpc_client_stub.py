from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Optional

from src.contracts.dto import WeatherDataDTO
from src.contracts.interfaces import IWDPCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("WDPRpcClientStub")


class WDPRpcClientStub(IWDPCallback):
    """
    Application Client Stub im WDP-Pod (Callback-Richtung!).
    Implementiert IWDPCallback und sendet CALLBACKs an den Caller.

    Wird typischerweise im WDPRpcSkeletonStub erzeugt,
    basierend auf msg.callback (CallbackSpec), das im REQUEST mitkam.
    """

    def __init__(self, rpc_client: ClientStub, callback_spec: CallbackSpec) -> None:
        self._rpc = rpc_client
        self._cb = callback_spec

    def on_weather_ready(
        self,
        *,
        request_id: str,
        api_id: int,
        result: Optional[WeatherDataDTO],
        error: Optional[str] = None,
    ) -> None:
        payload = {
            "api_id": api_id,
            "result": asdict(result) if result is not None else None,
            "error": error,
        }

        log.info(
            "[%s] CALLBACK -> %s:%d method=%s api_id=%s has_result=%s error=%s",
            request_id,
            self._cb.host,
            self._cb.port,
            self._cb.method,
            api_id,
            result is not None,
            error,
        )

        # CALLBACK senden + ACK abwarten
        self._rpc.invoke_callback(
            target_host=self._cb.host,
            target_port=self._cb.port,
            correlation_id=request_id,
            callback_method=self._cb.method,
            payload=payload,
        )