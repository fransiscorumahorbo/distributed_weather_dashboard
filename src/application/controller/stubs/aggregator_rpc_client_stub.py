from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Optional

from src.contracts.dto import WeatherDataDTO
from src.contracts.interfaces import IAggregator, IAggregatorCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("AggregatorRpcClientStub")


class AggregatorRpcClientStub(IAggregator):
    """
    Runs in Controller pod.
    Implements IAggregator but sends REQUEST via RPC to Aggregator service.
    """

    def __init__(
        self,
        *,
        rpc_client: ClientStub,
        agg_host: str,
        agg_port: int,
        request_method: str,
        callback_host: str,
        callback_port: int,
        callback_method: str,
    ) -> None:
        self._rpc = rpc_client
        self._agg_host = agg_host
        self._agg_port = agg_port
        self._request_method = request_method

        self._cb = CallbackSpec(
            host=callback_host,
            port=callback_port,
            method=callback_method,
        )

    def aggregate(
        self,
        *,
        request_id: str,
        dto1: Optional[WeatherDataDTO],
        dto2: Optional[WeatherDataDTO],
        dto3: Optional[WeatherDataDTO],
        callback: IAggregatorCallback,  # not sent (interface-only)
    ) -> None:
        _ = callback

        args = {
            "dto1": asdict(dto1) if dto1 is not None else None,
            "dto2": asdict(dto2) if dto2 is not None else None,
            "dto3": asdict(dto3) if dto3 is not None else None,
        }

        log.info(
            "[%s] RPC -> Aggregator %s:%d method=%s",
            request_id, self._agg_host, self._agg_port, self._request_method
        )

        self._rpc.invoke(
            target_host=self._agg_host,
            target_port=self._agg_port,
            correlation_id=request_id,
            method=self._request_method,
            args=args,
            callback=self._cb,
        )