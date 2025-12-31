from __future__ import annotations

import os

from src.contracts.interfaces import IWDP
from src.middleware.rpc_mw.client_stub import ClientStub
from src.application.controller.stubs.wdp_rpc_client_stub import WDPRpcClientStub


class WDPFactory:
    @staticmethod
    def create_wdp(controller_callback_host: str, controller_callback_port: int) -> WDPRpcClientStub:
        """
        Creates an IWDP access point for the Controller.
        In MODE=rpc this is a remote RPC stub to the WDP service.
        """
        mode = os.getenv("MODE", "rpc").lower()

        if mode == "local":
            raise RuntimeError(
                "MODE=local ist aktuell nicht unterstützt (WDP läuft in eigenem Pod)."
            )

        # MODE=rpc
        # Prefer "service name" envs; fallback to the component envs if someone reuses them
        wdp_host = os.getenv("WDP_HOST", os.getenv("WDP_RPC_HOST", "wdp"))
        wdp_port = int(os.getenv("WDP_PORT", os.getenv("WDP_RPC_PORT", "7100")))
        wdp_method = os.getenv("WDP_METHOD", os.getenv("WDP_RPC_METHOD", "get_weather"))

        rpc_client = ClientStub(
            default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
            max_retries=int(os.getenv("RPC_MAX_RETRIES", "2")),
            backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
        )

        return WDPRpcClientStub(
            rpc_client=rpc_client,
            wdp_host=wdp_host,
            wdp_port=wdp_port,
            request_method=wdp_method,
            # where WDP should callback to:
            callback_host=controller_callback_host,
            callback_port=controller_callback_port,
            callback_method="on_weather_ready",
        )