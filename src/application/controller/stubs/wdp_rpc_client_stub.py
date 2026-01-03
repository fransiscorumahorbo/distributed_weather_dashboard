from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Dict, Tuple

from src.contracts.dto import WeatherRequestDTO
from src.contracts.interfaces import IWDP, WDPCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("WDPRpcClientStub")


class WDPRpcClientStub(IWDP):
    """
    Controller -> WDP REQUEST stub (implements IWDP).

    WICHTIG:
    - Routing pro api_id: 1..3 können unterschiedliche WDP-Hosts/Ports haben.
    - callback object wird NICHT serialisiert; stattdessen CallbackSpec.
    """

    def __init__(
        self,
        *,
        rpc_client: ClientStub,
        targets: Dict[int, Tuple[str, int]],   # <- NEU: pro api_id ein Ziel
        request_method: str,
        callback_host: str,
        callback_port: int,
        callback_method: str = "on_weather_ready",
    ) -> None:
        self._rpc = rpc_client
        self._targets = targets
        self._request_method = request_method
        self._cb = CallbackSpec(host=callback_host, port=callback_port, method=callback_method)

    def get_weather(
        self,
        *,
        request: WeatherRequestDTO,
        request_id: str,
        api_id: int,
        callback: WDPCallback,
    ) -> None:
        # callback object ignored (cannot be shipped)
        _ = callback

        if api_id not in self._targets:
            raise ValueError(f"Unknown api_id={api_id}; targets={list(self._targets.keys())}")

        host, port = self._targets[api_id]

        args = {
            "api_id": api_id,
            "request": asdict(request),
        }

        log.info(
            "[%s] RPC -> WDP api_id=%s target=%s:%d method=%s",
            request_id, api_id, host, port, self._request_method
        )

        self._rpc.invoke(
            target_host=host,
            target_port=port,
            correlation_id=request_id,
            method=self._request_method,
            args=args,
            callback=self._cb,
        )