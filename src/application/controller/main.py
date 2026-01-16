from __future__ import annotations

import os
import logging

from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.client_stub import ClientStub

from src.application.controller.timezone_service import TimezoneService
from src.application.controller.wdp_facade import WDPFacade
from src.application.controller.request_handler import RequestHandler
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
    controller_rpc_host = os.getenv("CONTROLLER_HOST", "0.0.0.0")
    controller_rpc_port = _env_int("CONTROLLER_PORT", 7002)
    controller_rpc_method = os.getenv("CONTROLLER_RPC_METHOD", "get_aggregated_weather")

    pod_ip = os.getenv("POD_IP")  # Downward API
    controller_callback_host = pod_ip or os.getenv("CONTROLLER_CALLBACK_HOST", "127.0.0.1")
    controller_callback_port = controller_rpc_port  # 7002

    controller_timeout_s = float(os.getenv("CONTROLLER_TIMEOUT_S", "4.5"))
    wdp_collect_timeout_s = float(os.getenv("WDP_COLLECT_TIMEOUT_S", "3.0"))

    rpc_client = ClientStub(
        default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
        max_retries=_env_int("RPC_MAX_RETRIES", 2),
        backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
    )

    rpc_skeleton = Skeleton(host=controller_rpc_host, port=controller_rpc_port)

    timezone_service = TimezoneService()

    wdp = WDPFactory.create_wdp(
        controller_callback_host=controller_callback_host,
        controller_callback_port=controller_callback_port,
        rpc_client=rpc_client,
    )
    aggregator = AggregatorFactory.create_aggregator(
        controller_callback_host=controller_callback_host,
        controller_callback_port=controller_callback_port,
        rpc_client=rpc_client,
    )

    wdp_facade = WDPFacade(wdp=wdp, collect_timeout_s=wdp_collect_timeout_s)

    request_handler = RequestHandler(
        timezone_service=timezone_service,
        wdp_facade=wdp_facade,
        aggregator=aggregator,
        controller_timeout_s=controller_timeout_s,
    )

    controller_rpc_stub = ControllerRpcSkeletonStub(
        controller=request_handler,                 # IController
        wdp_callback_target=wdp_facade,             # IWDPCallback
        aggregator_callback_target=request_handler, # IAggregatorCallback
        rpc_skeleton=rpc_skeleton,
        rpc_client_for_view_callbacks=rpc_client,
        request_method=controller_rpc_method,
        wdp_callback_method="on_weather_ready",
        agg_callback_method="on_aggregated_result",
    )
    controller_rpc_stub.register()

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