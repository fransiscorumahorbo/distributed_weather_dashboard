from __future__ import annotations

import os

from src.contracts.interfaces import IAggregator
from src.middleware.rpc_mw.client_stub import ClientStub
from src.application.controller.stubs.aggregator_rpc_client_stub import AggregatorRpcClientStub


class AggregatorFactory:
    @staticmethod
    def create_aggregator(controller_callback_host: str, controller_callback_port: int) -> AggregatorRpcClientStub:
        """
        Creates an IAggregator access point for the Controller.
        In MODE=rpc this is a remote RPC stub to the Aggregator pod.
        """
        mode = os.getenv("MODE", "rpc").lower()

        if mode == "local":
            raise RuntimeError(
                "MODE=local ist aktuell nicht unterstützt (Aggregator läuft in eigenem Pod)."
            )

        agg_host = os.getenv("AGG_HOST", os.getenv("AGG_RPC_HOST", "aggregator"))
        agg_port = int(os.getenv("AGG_PORT", os.getenv("AGG_RPC_PORT", "7003")))
        agg_method = os.getenv("AGG_METHOD", os.getenv("AGG_RPC_METHOD", "aggregate"))

        rpc_client = ClientStub(
            default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
            max_retries=int(os.getenv("RPC_MAX_RETRIES", "2")),
            backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
        )

        return AggregatorRpcClientStub(
            rpc_client=rpc_client,
            agg_host=agg_host,
            agg_port=agg_port,
            request_method=agg_method,
            # where Aggregator should callback to:
            callback_host=controller_callback_host,
            callback_port=controller_callback_port,
            callback_method="on_aggregated_result",
        )