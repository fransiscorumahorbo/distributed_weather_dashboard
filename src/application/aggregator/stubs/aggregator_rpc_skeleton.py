from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from src.application.aggregator.aggregator import Aggregator
from src.contracts.dto import WeatherDataDTO
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import RpcMessage, CallbackSpec
from src.middleware.rpc_mw.skeleton import Skeleton

from src.application.aggregator.stubs.aggregator_rpc_client_stub import AggregatorRpcClientStub

log = logging.getLogger("AggregatorRpcSkeletonStub")


class AggregatorRpcSkeletonStub:
    """
    Application Skeleton Stub im AGGREGATOR-Pod.
    Registriert "aggregate" am RPC Skeleton und ruft den echten Aggregator (void) auf.
    """

    def __init__(
        self,
        aggregator: Aggregator,
        rpc_skeleton: Skeleton,
        rpc_client: ClientStub,
        *,
        rpc_method: str = "aggregate",
    ) -> None:
        self._aggregator = aggregator
        self._skel = rpc_skeleton
        self._rpc = rpc_client
        self._rpc_method = rpc_method

    def register(self) -> None:
        def on_aggregate(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            args = msg.args or {}

            cb: Optional[CallbackSpec] = msg.callback
            if cb is None:
                log.error("[%s] aggregate: missing callback spec", request_id)
                return

            dto1 = self._dto_from_dict(args.get("dto1"))
            dto2 = self._dto_from_dict(args.get("dto2"))
            dto3 = self._dto_from_dict(args.get("dto3"))

            callback_stub = AggregatorRpcClientStub(self._rpc, cb)

            log.info("[%s] RX aggregate -> calling real Aggregator", request_id)

            self._aggregator.aggregate(
                request_id=request_id,
                dto1=dto1,
                dto2=dto2,
                dto3=dto3,
                callback=callback_stub,
            )

        self._skel.register(self._rpc_method, on_aggregate)
        log.info("[AggregatorRpcSkeletonStub] registered method=%s", self._rpc_method)

    @staticmethod
    def _dto_from_dict(raw: Any) -> Optional[WeatherDataDTO]:
        if raw is None:
            return None
        if not isinstance(raw, dict):
            return None
        return WeatherDataDTO(**raw)