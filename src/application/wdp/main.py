from __future__ import annotations

import os
import logging

from src.application.wdp.cache import InMemoryTTLCache
from src.application.wdp.stubs.wdp_http_client_stub import WdpHttpProxyStub
from src.application.wdp.wdp_handler import WDPHandler

from src.middleware.http_mw.http_client_stub import HttpClientStub
from src.middleware.rpc_mw.skeleton import Skeleton
from src.middleware.rpc_mw.client_stub import ClientStub

from src.application.wdp.stubs.wdp_rpc_skeleton import WDPRpcSkeletonStub


# ---------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s - %(message)s",
)
log = logging.getLogger("WDP_MAIN")


def _env_int(name: str, default: int) -> int:
    v = os.getenv(name)
    if v is None or not v.strip():
        return default
    return int(v)


def main() -> None:
    # -----------------------------------------------------------------
    # Config (ENV)
    # -----------------------------------------------------------------
    rpc_host = os.getenv("WDP_RPC_HOST", "0.0.0.0")
    rpc_port = _env_int("WDP_RPC_PORT", 7100)

    cache_ttl_s = _env_int("WDP_CACHE_TTL_S", 60)

    # -----------------------------------------------------------------
    # Build Application objects
    # -----------------------------------------------------------------
    cache = InMemoryTTLCache(ttl_seconds=cache_ttl_s)

    http_client = HttpClientStub()

    # HTTP middleware piece used by the proxy (WDP calls external APIs via HTTP MW)
    http_client_stub = WdpHttpProxyStub(http_client)

    # WDP core logic
    wdp = WDPHandler(cache=cache, proxy=http_client_stub)

    # -----------------------------------------------------------------
    # RPC Middleware objects (inside WDP pod)
    # -----------------------------------------------------------------
    rpc_skeleton = Skeleton(host=rpc_host, port=rpc_port)
    rpc_client = ClientStub(
        default_timeout_s=float(os.getenv("RPC_ACK_TIMEOUT_S", "1.0")),
        max_retries=_env_int("RPC_MAX_RETRIES", 2),
        backoff_s=float(os.getenv("RPC_BACKOFF_S", "0.2")),
    )

    # -----------------------------------------------------------------
    # Register Application RPC Skeleton Stub
    # -----------------------------------------------------------------
    wdp_rpc_skel_stub = WDPRpcSkeletonStub(
        wdp=wdp,
        rpc_skeleton=rpc_skeleton,
        rpc_client=rpc_client,
        request_method=os.getenv("WDP_RPC_METHOD", "get_weather"),
    )
    wdp_rpc_skel_stub.register()

    # -----------------------------------------------------------------
    # Start Skeleton (blocking) in main thread
    # -----------------------------------------------------------------
    log.info("WDP RPC Skeleton starting on %s:%d", rpc_host, rpc_port)
    rpc_skeleton.start()


if __name__ == "__main__":
    main()