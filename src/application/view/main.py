from __future__ import annotations

import os
import threading
import logging

from src.application.view.view import View
from src.middleware.http_mw.http_server_stub import HttpServerStub
from src.middleware.rpc_mw.skeleton import Skeleton as RpcSkeleton

from src.application.view.stubs.view_http_skeleton import ViewHttpSkeletonStub
from src.application.view.stubs.view_rpc_skeleton import ViewRpcSkeletonStub
from src.application.view.factory.controller_factory import ControllerFactory

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("VIEW_MAIN")


def main() -> None:
    # --- Config ---
    http_host = os.getenv("HTTP_HOST", "0.0.0.0")
    http_port = int(os.getenv("HTTP_PORT", "5001"))

    view_rpc_bind_host = os.getenv("VIEW_RPC_BIND_HOST", "0.0.0.0")
    view_rpc_advertise_host = os.getenv("VIEW_RPC_ADVERTISE_HOST", view_rpc_bind_host)
    view_rpc_port = int(os.getenv("VIEW_RPC_PORT", "7001"))

    # --- RPC Skeleton (View-Pod) für CALLBACKS starten ---
    rpc_skeleton = RpcSkeleton(host=view_rpc_bind_host, port=view_rpc_port)

    # --- Controller Port (View -> Controller) via Factory ---
    controller = ControllerFactory.create_controller(
        view_callback_host=view_rpc_advertise_host,
        view_callback_port=view_rpc_port,
    )

    # --- View erstellen (braucht IRequestHandler) ---
    view = View(controller=controller, timeout_s=float(os.getenv("VIEW_TIMEOUT_S", "5.0")))

    # --- HTTP Middleware + HTTP-Skeleton-Stub verdrahten ---
    http_server = HttpServerStub()  # liest HTTP_HOST/HTTP_PORT aus ENV bei dir
    view_http_stub = ViewHttpSkeletonStub(view=view, http_server_stub=http_server)
    view_http_stub.register()

    # --- RPC Skeleton Stub (für CALLBACK-Methode) registrieren ---
    view_rpc_stub = ViewRpcSkeletonStub(view=view, rpc_skeleton=rpc_skeleton)
    view_rpc_stub.register()

    # --- Start: RPC Skeleton in Thread, HTTP Server blockiert im Main ---
    t = threading.Thread(target=rpc_skeleton.start, daemon=True)
    t.start()
    log.info("View RPC Skeleton started on %s:%d", view_rpc_bind_host, view_rpc_port)

    # HTTP Server läuft i.d.R. blockierend
    log.info("View HTTP Server starting on %s:%d", http_host, http_port)
    http_server.run()


if __name__ == "__main__":
    main()