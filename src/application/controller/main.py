from __future__ import annotations

import os
import logging

from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.client_stub import ClientStub
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec

from src.application.controller.request_handler import RequestHandler
from src.application.controller.timezone_service import TimezoneService
from src.application.controller.wdp_facade import WDPFacade

from src.application.controller.stubs.controller_rpc_skeleton import ControllerRpcSkeletonStub


from src.application.controller.factory.wdp_factory import WDPFactory
from src.application.controller.factory.aggregator_factory import AggregatorFactory

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("CONTROLLER_MAIN")


def _env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except Exception:
        return default


def main() -> None:
    # -------------------------------
    # Controller RPC server (incoming)
    # -------------------------------
    controller_rpc_host = os.getenv("CONTROLLER_RPC_HOST", "0.0.0.0")
    controller_rpc_port = _env_int("CONTROLLER_RPC_PORT", 7002)

    controller_rpc_method = os.getenv("CONTROLLER_RPC_METHOD", "get_aggregated_weather")

    # -------------------------------
    # Controller callback address (outgoing services -> controller)
    # IMPORTANT in K8s: should be resolvable from other pods (e.g. service name "controller")
    # -------------------------------
    controller_callback_host = os.getenv("CONTROLLER_CALLBACK_HOST", "controller")
    controller_callback_port = _env_int("CONTROLLER_CALLBACK_PORT", controller_rpc_port)

    # -------------------------------
    # Timeouts
    # -------------------------------
    controller_timeout_s = float(os.getenv("CONTROLLER_TIMEOUT_S", "4.5"))
    wdp_collect_timeout_s = float(os.getenv("WDP_COLLECT_TIMEOUT_S", "3.0"))

    # RPC ACK behavior
    rpc_client = ClientStub(
        default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
        max_retries=_env_int("RPC_MAX_RETRIES", 2),
        backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
    )

    # -------------------------------
    # RPC server skeleton
    # -------------------------------
    rpc_skeleton = Skeleton(host=controller_rpc_host, port=controller_rpc_port)

    # -------------------------------
    # Build Controller internals
    # -------------------------------
    timezone_service = TimezoneService()

    # ✅ Create downstream access points via factories
    # These factories read env vars like WDP_HOST/WDP_PORT/WDP_METHOD and AGG_HOST/AGG_PORT/AGG_METHOD internally.
    wdp_access = WDPFactory.create_wdp(
        controller_callback_host=controller_callback_host,
        controller_callback_port=controller_callback_port,
    )
    agg_access = AggregatorFactory.create_aggregator(
        controller_callback_host=controller_callback_host,
        controller_callback_port=controller_callback_port,
    )

    # Callback spec for Aggregator -> Controller (what the Controller exposes as callback endpoint)
    # (WDP callback spec is embedded in the WDPFactory stub; see callback_method="on_weather_ready")
    agg_to_controller_cb = CallbackSpec(
        host=controller_callback_host,
        port=controller_callback_port,
        method="on_aggregated_result",
    )

    # Facade uses the IWDP returned by the factory (RPC client stub)
    wdp_to_controller_cb = CallbackSpec(
        host=controller_callback_host,
        port=controller_callback_port,
        method="on_weather_ready",
    )

    wdp_facade = WDPFacade(
        wdp_access=wdp_access,
        callback_to_controller=wdp_to_controller_cb,
    )

    request_handler = RequestHandler(
        rpc_client=rpc_client,
        timezone_service=timezone_service,
        wdp_facade=wdp_facade,
        agg_access=agg_access,
        callback_to_controller_for_aggregator=agg_to_controller_cb,
        controller_timeout_s=controller_timeout_s,
        wdp_collect_timeout_s=wdp_collect_timeout_s,
    )

    controller_rpc_stub = ControllerRpcSkeletonStub(
        request_handler=request_handler,
        rpc_skeleton=rpc_skeleton,
        request_method=controller_rpc_method,
        wdp_callback_method="on_weather_ready",
        agg_callback_method="on_aggregated_result",
    )
    controller_rpc_stub.register()

    # -------------------------------
    # Start (blockierende loop)
    # -------------------------------
    log.info("Controller RPC Skeleton starting on %s:%d", controller_rpc_host, controller_rpc_port)
    try:
        rpc_skeleton.start()
    except KeyboardInterrupt:
        log.info("KeyboardInterrupt -> stopping skeleton...")
    finally:
        rpc_skeleton.stop()
        log.info("Controller stopped.")


if __name__ == "__main__":
    main()