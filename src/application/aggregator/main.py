from __future__ import annotations

import os
import logging

from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.client_stub import ClientStub

from src.application.aggregator.aggregator import Aggregator
from src.application.aggregator.stubs.aggregator_rpc_skeleton import AggregatorRpcSkeletonStub


# ---------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s"
)
log = logging.getLogger("AGGREGATOR_MAIN")


def main() -> None:
    # Host/Port per ENV (damit es in K8s nicht hardcoded ist)
    host = os.getenv("AGG_RPC_HOST", "0.0.0.0")
    port = int(os.getenv("AGG_RPC_PORT", "7003"))

    # RPC Middleware
    rpc_skeleton = Skeleton(host=host, port=port)

    # ClientStub braucht der Aggregator, um später CALLBACKs zurückzusenden
    rpc_client = ClientStub(
        default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
        max_retries=int(os.getenv("RPC_MAX_RETRIES", "2")),
        backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
    )

    # Application (Logik)
    aggregator = Aggregator()

    # Application Skeleton Stub (registriert "aggregate" am Skeleton)
    agg_rpc_skel_stub = AggregatorRpcSkeletonStub(
        aggregator=aggregator,
        rpc_skeleton=rpc_skeleton,
        rpc_client=rpc_client,
        rpc_method=os.getenv("AGG_RPC_METHOD", "aggregate"),
    )
    agg_rpc_skel_stub.register()

    # Start (blockierend)
    log.info("Aggregator RPC Skeleton starting on %s:%d", host, port)
    try:
        rpc_skeleton.start()
    except KeyboardInterrupt:
        log.info("KeyboardInterrupt -> stopping skeleton...")
    finally:
        rpc_skeleton.stop()
        log.info("Aggregator stopped.")


if __name__ == "__main__":
    main()