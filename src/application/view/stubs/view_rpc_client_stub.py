from __future__ import annotations

import logging
from typing import Optional

from src.contracts.interfaces import IRequestHandler, RequestHandlerCallback
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

log = logging.getLogger("ViewRpcClientStub")


class ViewRpcClientStub(IRequestHandler):
    """
    Application Client Stub im View-Pod.
    Implementiert IController, ruft aber remote den Controller-Pod per RPC auf.

    IMPORTANT:
    - get_aggregated_weather(...) ist void/asynchron.
    - Wir schicken REQUEST an Controller-Skeleton und bekommen nur ACK.
    - Das Ergebnis kommt später als CALLBACK an das View-Skeleton (in diesem Pod).
    """

    def __init__(
        self,
        rpc_client: ClientStub,
        *,
        controller_host: str,
        controller_port: int,
        callback_host: str,
        callback_port: int,
        controller_method: str = "get_aggregated_weather",
        callback_method: str = "on_aggregated_weather_ready",
    ) -> None:
        self._rpc = rpc_client
        self._controller_host = controller_host
        self._controller_port = controller_port
        self._controller_method = controller_method

        # Wohin der Controller später CALLBACK schicken soll (View-Pod Skeleton)
        self._callback = CallbackSpec(
            host=callback_host,
            port=callback_port,
            method=callback_method,
        )

    def get_aggregated_weather(
        self,
        *,
        request_id: str,
        city: str,
        country: str,
        lat: float,
        lon: float,
        callback: RequestHandlerCallback,  # wird lokal übergeben, aber NICHT serialisiert/versendet
    ) -> None:
        """
        Void: schickt nur REQUEST + callback-spec (Host/Port/Method) an den Controller-Pod.
        Der Controller ruft später den Callback am View-Skeleton auf.
        """

        # callback-Objekt selbst darf NICHT über die Leitung -> nur callback-spec.
        # (Wir behalten den Parameter nur, weil das Interface so definiert ist.)
        _ = callback

        args = {
            "city": city,
            "country": country,
            "lat": lat,
            "lon": lon,
        }

        log.info(
            "[%s] RPC -> Controller %s:%d method=%s",
            request_id, self._controller_host, self._controller_port, self._controller_method
        )

        # REQUEST -> wartet nur auf ACK / ERROR
        self._rpc.invoke(
            target_host=self._controller_host,
            target_port=self._controller_port,
            correlation_id=request_id,
            method=self._controller_method,
            args=args,
            callback=self._callback,
        )