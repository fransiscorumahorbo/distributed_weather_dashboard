from __future__ import annotations
import os

from src.contracts.interfaces import IRequestHandler
from src.middleware.rpc_mw.client_stub import ClientStub
from src.application.view.stubs.view_rpc_client_stub import ViewRpcClientStub

# optional für local-mode
# from src.application.controller.controller import Controller

class ControllerFactory:
    @staticmethod
    def create_controller(view_callback_host: str, view_callback_port: int) -> IRequestHandler:
        mode = os.getenv("MODE", "rpc").lower()

        if mode == "local":
            # evtl. später hinzufügen
            raise RuntimeError("MODE=local ist nur möglich, wenn Controller im selben Prozess verdrahtet wird.")
        else:
            # MODE=rpc: View redet immer über RPC zum Controller-Pod
            controller_host = os.getenv("CONTROLLER_RPC_HOST", "controller")
            controller_port = int(os.getenv("CONTROLLER_RPC_PORT", "7002"))

            rpc_client = ClientStub(
                default_timeout_s=float(os.getenv("RPC_TIMEOUT_S", "1.0")),
                max_retries=int(os.getenv("RPC_RETRIES", "2")),
                backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
            )

            return ViewRpcClientStub(
                rpc_client=rpc_client,
                controller_host=controller_host,
                controller_port=controller_port,
                # wichtig: wohin der Controller später callbacken soll:
                callback_host=view_callback_host,
                callback_port=view_callback_port,
            )