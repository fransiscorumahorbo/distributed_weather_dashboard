from __future__ import annotations

import logging
from dataclasses import asdict

from src.contracts.dto import WeatherRequestDTO
from src.contracts.interfaces import IWDP, IWDPCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("WDPRpcClientStub")


class WDPRpcClientStub(IWDP):
    """
    Runs in Controller pod.
    Implements IWDP but sends REQUEST via RPC to WDP service.
    The callback object is NOT serialized; we send only a CallbackSpec.
    """

    def __init__(
        self,
        *,
        rpc_client: ClientStub,
        wdp_host: str,
        wdp_port: int,
        request_method: str,
        callback_host: str,
        callback_port: int,
        callback_method: str,
    ) -> None:
        self._rpc = rpc_client
        self._wdp_host = wdp_host
        self._wdp_port = wdp_port
        self._request_method = request_method

        self._cb = CallbackSpec(
            host=callback_host,
            port=callback_port,
            method=callback_method,
        )

    def get_weather(
        self,
        *,
        request: WeatherRequestDTO,
        request_id: str,
        api_id: int,
        callback: IWDPCallback,  # not sent (interface-only)
    ) -> None:
        _ = callback

        args = {
            "api_id": api_id,
            "request": asdict(request),
        }

        log.info(
            "[%s] RPC -> WDP %s:%d method=%s api_id=%s",
            request_id, self._wdp_host, self._wdp_port, self._request_method, api_id
        )

        self._rpc.invoke(
            target_host=self._wdp_host,
            target_port=self._wdp_port,
            correlation_id=request_id,
            method=self._request_method,
            args=args,
            callback=self._cb,
        )