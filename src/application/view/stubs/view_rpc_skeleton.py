from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.rpc_protocol import RpcMessage
from src.application.view.view import View
from src.contracts.dto import AggregatedDTO

log = logging.getLogger("ViewRpcSkeletonStub")


class ViewRpcSkeletonStub:
    """
    Application Skeleton Stub im View-Pod.
    Nimmt CALLBACKs vom Controller-Pod an und ruft die echte View (Callback-Interface) auf.

    Der Controller sendet später:
      msg_type="CALLBACK"
      correlation_id=<request_id>
      method="on_aggregated_weather_ready"
      payload={ "result": <dict|None>, "error": <str|None> }
    """

    def __init__(
        self,
        view: View,
        rpc_skeleton: Skeleton,
        *,
        callback_method: str = "on_aggregated_weather_ready",
    ) -> None:
        self._view = view
        self._skel = rpc_skeleton
        self._callback_method = callback_method

    def register(self) -> None:
        """
        Registriert Callback-Methoden am lokalen Skeleton.
        """

        def on_aggregated_weather_ready(msg: RpcMessage) -> None:
            request_id = msg.correlation_id
            payload = msg.payload or {}

            result: Optional[AggregatedDTO] = None
            error: Optional[str] = None

            if isinstance(payload, dict):
                error = payload.get("error")
                raw_result = payload.get("result")

                if raw_result is None:
                    result = None
                elif isinstance(raw_result, dict):
                    result = self._aggregated_from_dict(raw_result)
                else:
                    # unerwartetes Format -> als Fehler durchreichen
                    error = error or f"Invalid result payload type: {type(raw_result)}"
                    result = None
            else:
                error = f"Invalid payload type: {type(payload)}"

            log.info("[%s] CALLBACK received (error=%s, has_result=%s)", request_id, error, result is not None)

            # In die echte View rein (setzt Event etc.)
            self._view.on_aggregated_weather_ready(
                request_id=request_id,
                result=result,
                error=error,
            )

        self._skel.register(self._callback_method, on_aggregated_weather_ready)
        log.info("[ViewRpcSkeletonStub] registered callback=%s", self._callback_method)

    @staticmethod
    def _aggregated_from_dict(d: Dict[str, Any]) -> AggregatedDTO:
        return AggregatedDTO(**d)