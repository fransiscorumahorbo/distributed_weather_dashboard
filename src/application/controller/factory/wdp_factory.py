from __future__ import annotations

import os
from typing import Optional, Dict, Tuple

from src.contracts.interfaces import IWDP
from src.middleware.rpc_mw.client_stub import ClientStub
from src.application.controller.stubs.wdp_rpc_client_stub import WDPRpcClientStub


class WDPFactory:
    @staticmethod
    def _env_int(key: str, default: int) -> int:
        try:
            return int(os.getenv(key, str(default)))
        except Exception:
            return default

    @staticmethod
    def create_wdp(
        *,
        controller_callback_host: str,
        controller_callback_port: int,
        rpc_client: Optional[ClientStub] = None,
    ) -> IWDP:
        mode = os.getenv("MODE", "rpc").lower()
        if mode == "local":
            raise RuntimeError("MODE=local is not supported for WDP in this setup")

        # Base fallback (K8s: "wdp", lokal: setz WDP_HOST=127.0.0.1)
        base_host = os.getenv("WDP_HOST", os.getenv("WDP_RPC_HOST", "wdp"))
        base_port = WDPFactory._env_int("WDP_PORT", WDPFactory._env_int("WDP_RPC_PORT", 7100))

        # Optional: pro Provider eigene Instanz
        # Wenn nicht gesetzt, fallen sie zurück auf base_host/base_port
        def hp(prefix: str, default_host: str, default_port: int) -> Tuple[str, int]:
            h = os.getenv(f"{prefix}_HOST", default_host)
            p = WDPFactory._env_int(f"{prefix}_PORT", default_port)
            return h, p

        targets: Dict[int, Tuple[str, int]] = {
            1: hp("WDP1", base_host, base_port),
            2: hp("WDP2", base_host, base_port),
            3: hp("WDP3", base_host, base_port),
        }

        wdp_method = os.getenv("WDP_METHOD", os.getenv("WDP_RPC_METHOD", "get_weather"))

        if rpc_client is None:
            rpc_client = ClientStub(
                default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
                max_retries=WDPFactory._env_int("RPC_MAX_RETRIES", 2),
                backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
            )

        return WDPRpcClientStub(
            rpc_client=rpc_client,
            targets=targets,
            request_method=wdp_method,
            callback_host=controller_callback_host,
            callback_port=controller_callback_port,
            callback_method="on_weather_ready",
        )