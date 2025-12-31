from __future__ import annotations

import logging

from src.contracts.dto import WeatherRequestDTO
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

from src.application.controller.stubs.wdp_rpc_client_stub import WDPRpcClientStub

log = logging.getLogger("WDPFacade")


class WDPFacade:
    """
    Facade: hides fan-out details from RequestHandler.
    It only sends requests; results come back via Controller callback method.
    """

    def __init__(
        self,
        *,
        wdp_access: WDPRpcClientStub,
        callback_to_controller: CallbackSpec,
    ) -> None:
        self._wdp = wdp_access
        self._cb = callback_to_controller

    def fetch_all(self, *, request_id: str, request: WeatherRequestDTO) -> None:
        for api_id in (1, 2, 3):
            try:
                self._wdp.get_weather(
                    request_id=request_id,
                    api_id=api_id,
                    request=request,
                    callback_to_controller=self._cb,
                )
            except Exception:
                log.exception("[%s] failed to invoke WDP api_id=%d", request_id, api_id)