from __future__ import annotations

import logging
from dataclasses import asdict
from typing import Any, Dict, Optional

from src.contracts.dto import AggregatedDTO
from src.contracts.interfaces import IAggregatorCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("AggregatorRpcClientStub")


class AggregatorRpcClientStub(IAggregatorCallback):
    """
    Läuft im Aggregator-Pod.
    Implementiert IAggregatorCallback und sendet das Ergebnis per RPC CALLBACK
    an das Skeleton des ursprünglichen Callers (z.B. Controller-Pod).
    """

    def __init__(self, rpc_client: ClientStub, callback_spec: CallbackSpec) -> None:
        self._rpc = rpc_client
        self._cb = callback_spec

    def on_aggregated_result(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        payload: Dict[str, Any] = {
            "result": asdict(result) if result is not None else None,
            "error": error,
        }

        log.info("[%s] -> RPC CALLBACK to %s:%d method=%s", request_id, self._cb.host, self._cb.port, self._cb.method)

        self._rpc.invoke_callback(
            target_host=self._cb.host,
            target_port=self._cb.port,
            correlation_id=request_id,
            callback_method=self._cb.method,
            payload=payload,
        )