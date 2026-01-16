from __future__ import annotations

import json
import socket
import threading
import time
import uuid
from time import perf_counter
from typing import Any, Dict

import pytest

from src.middleware.rpc_mw.skeleton import Skeleton, _SeenMessageCache
from src.middleware.rpc_mw.client_stub import ClientStub, RpcRemoteError
from src.middleware.rpc_mw.rpc_protocol import RpcMessage, CallbackSpec


# -----------------------
# HHilfsmethoden
# -----------------------

def free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def wait_port_open(host: str, port: int, timeout_s: float = 2.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            with socket.create_connection((host, port), timeout=0.2):
                return
        except OSError:
            time.sleep(0.02)
    raise TimeoutError(f"Port not open: {host}:{port}")


def start_skeleton(host: str, port: int) -> tuple[Skeleton, threading.Thread]:
    skel = Skeleton(host=host, port=port)
    t = threading.Thread(target=skel.start, daemon=True)
    t.start()
    wait_port_open(host, port)
    return skel, t


def stop_skeleton(skel: Skeleton, t: threading.Thread) -> None:
    skel.stop()
    t.join(timeout=1.0)


def send_raw_line(host: str, port: int, line: str, timeout_s: float = 1.0) -> str:
    with socket.create_connection((host, port), timeout=timeout_s) as s:
        s.settimeout(timeout_s)
        s.sendall(line.encode("utf-8"))
        buf = bytearray()
        while True:
            ch = s.recv(1)
            if not ch:
                break
            if ch == b"\n":
                break
            buf.extend(ch)
        return buf.decode("utf-8", errors="replace")


# -----------------------
# Tests: Seen cache
# -----------------------

def test_seen_message_cache_ttl_cleanup():
    cache = _SeenMessageCache(ttl_s=1)
    mid = "m1"
    assert cache.seen(mid) is False
    cache.mark(mid)
    assert cache.seen(mid) is True

    # force-expire quickly by using tiny TTL
    cache2 = _SeenMessageCache(ttl_s=0)
    cache2.mark("m2")
    # immediate cleanup should remove it
    assert cache2.seen("m2") is False


# -----------------------
# Tests: Skeleton basics
# -----------------------

def test_skeleton_method_not_found_returns_error():
    host, port = "127.0.0.1", free_port()
    skel, t = start_skeleton(host, port)
    try:
        msg = RpcMessage(
            msg_type="REQUEST",
            correlation_id="corr-1",
            message_id=str(uuid.uuid4()),
            method="no_such_method",
            args={"a": 1},
            callback=CallbackSpec(host="127.0.0.1", port=9999, method="cb"),
        )
        resp_line = send_raw_line(host, port, msg.to_json_line())
        raw = json.loads(resp_line)
        assert raw["msg_type"] == "ERROR"
        assert "Method not found" in raw["error"]
    finally:
        stop_skeleton(skel, t)


def test_skeleton_ack_is_immediate_and_handler_runs_async():
    host, port = "127.0.0.1", free_port()
    skel, t = start_skeleton(host, port)

    invoked = threading.Event()
    finished = threading.Event()

    def slow_void(msg: RpcMessage) -> None:
        invoked.set()
        time.sleep(0.25)
        finished.set()

    skel.register("slow", slow_void)

    try:
        client = ClientStub(default_timeout_s=1.0, max_retries=0)

        corr = str(uuid.uuid4())
        cb = CallbackSpec(host="127.0.0.1", port=9999, method="cb")

        start = perf_counter()
        ack = client.invoke(
            target_host=host,
            target_port=port,
            correlation_id=corr,
            method="slow",
            args={"x": 1},
            callback=cb,
        )
        dt = perf_counter() - start

        # ACK must return quickly, not after 0.25s
        assert ack.msg_type == "ACK"
        assert dt < 0.15, f"ACK took too long ({dt:.3f}s) -> handler blocks ACK?"

        # handler should run after ACK (async)
        assert invoked.wait(1.0) is True
        assert finished.wait(2.0) is True

    finally:
        stop_skeleton(skel, t)


def test_skeleton_dedupe_same_message_id_executes_once():
    host, port = "127.0.0.1", free_port()
    skel, t = start_skeleton(host, port)

    lock = threading.Lock()
    calls = {"n": 0}
    done = threading.Event()

    def handler(msg: RpcMessage) -> None:
        with lock:
            calls["n"] += 1
        done.set()

    skel.register("work", handler)

    try:
        corr = "corr-dup"
        fixed_mid = "MID-FIXED-123"

        msg = RpcMessage(
            msg_type="REQUEST",
            correlation_id=corr,
            message_id=fixed_mid,
            method="work",
            args={"a": 1},
            callback=CallbackSpec(host="127.0.0.1", port=9999, method="cb"),
        )

        # Send same message twice (simulates retry with same message_id)
        resp1 = json.loads(send_raw_line(host, port, msg.to_json_line()))
        resp2 = json.loads(send_raw_line(host, port, msg.to_json_line()))

        assert resp1["msg_type"] == "ACK"
        assert resp2["msg_type"] == "ACK"

        assert done.wait(1.0) is True
        time.sleep(0.1)  # allow any duplicate async invoke to happen (shouldn't)

        assert calls["n"] == 1, f"expected exactly 1 execution, got {calls['n']}"

    finally:
        stop_skeleton(skel, t)


# -----------------------
# Tests: Full flow REQUEST -> CALLBACK
# -----------------------

def test_request_triggers_callback_and_callback_is_acked():
    # Pod A: callback receiver (Skeleton)
    a_host, a_port = "127.0.0.1", free_port()
    a_skel, a_thr = start_skeleton(a_host, a_port)

    cb_got = threading.Event()
    cb_payload: Dict[str, Any] = {}

    def on_result(msg: RpcMessage) -> None:
        # callback payload is stored in msg.payload
        nonlocal cb_payload
        cb_payload = msg.payload if isinstance(msg.payload, dict) else {"payload": msg.payload}
        cb_got.set()

    a_skel.register("on_result", on_result)

    # Pod B: worker (Skeleton)
    b_host, b_port = "127.0.0.1", free_port()
    b_skel, b_thr = start_skeleton(b_host, b_port)

    # Pod B uses ClientStub to send callback back to A
    b_client = ClientStub(default_timeout_s=1.0, max_retries=0)

    def do_work(msg: RpcMessage) -> None:
        # simulate some computation
        time.sleep(0.05)

        assert msg.callback is not None
        payload = {"ok": True, "answer": 42}

        # CALLBACK back to A
        ack = b_client.send_callback(
            target_host=msg.callback.host,
            target_port=msg.callback.port,
            correlation_id=msg.correlation_id,
            callback_method=msg.callback.method,
            payload=payload,
        )
        assert ack.msg_type == "ACK"

    b_skel.register("do_work", do_work)

    try:
        # Pod A sends REQUEST to Pod B with callback spec pointing to A
        a_client = ClientStub(default_timeout_s=1.0, max_retries=0)
        corr = str(uuid.uuid4())

        ack = a_client.invoke(
            target_host=b_host,
            target_port=b_port,
            correlation_id=corr,
            method="do_work",
            args={"city": "Hamburg"},
            callback=CallbackSpec(host=a_host, port=a_port, method="on_result"),
        )
        assert ack.msg_type == "ACK"

        assert cb_got.wait(2.0) is True, "Callback did not arrive"
        assert cb_payload == {"ok": True, "answer": 42}

    finally:
        stop_skeleton(b_skel, b_thr)
        stop_skeleton(a_skel, a_thr)


# -----------------------
# Tests: ClientStub behavior
# -----------------------

def test_clientstub_unknown_method_raises_remote_error():
    host, port = "127.0.0.1", free_port()
    skel, t = start_skeleton(host, port)
    try:
        client = ClientStub(default_timeout_s=1.0, max_retries=0)
        with pytest.raises(RpcRemoteError):
            client.invoke(
                target_host=host,
                target_port=port,
                correlation_id=str(uuid.uuid4()),
                method="does_not_exist",
                args={},
                callback=CallbackSpec(host="127.0.0.1", port=9999, method="cb"),
            )
    finally:
        stop_skeleton(skel, t)


def test_clientstub_retries_until_server_starts():
    host, port = "127.0.0.1", free_port()

    client = ClientStub(default_timeout_s=0.3, max_retries=5, backoff_s=0.05)
    corr = str(uuid.uuid4())

    # start skeleton later
    started = threading.Event()

    def start_later():
        time.sleep(0.15)
        skel, thr = start_skeleton(host, port)
        started.set()

        # register method after start
        def noop(msg: RpcMessage) -> None:
            return

        skel.register("noop", noop)

        # keep server alive a bit
        time.sleep(0.5)
        stop_skeleton(skel, thr)

    threading.Thread(target=start_later, daemon=True).start()

    # call should succeed after retries
    ack = client.invoke(
        target_host=host,
        target_port=port,
        correlation_id=corr,
        method="noop",
        args={},
        callback=CallbackSpec(host="127.0.0.1", port=9999, method="cb"),
    )
    assert ack.msg_type == "ACK"
    assert started.wait(1.0) is True


def test_clientstub_unexpected_response_type_turns_into_remote_error():
    host, port = "127.0.0.1", free_port()
    ready_evt = threading.Event()

    def dummy_server():
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind((host, port))
        srv.listen(5)
        ready_evt.set()  # <-- signal: server is listening

        conn, _ = srv.accept()
        _ = conn.recv(4096)  # read request

        bad = {"msg_type": "WEIRD", "correlation_id": "c", "message_id": "m"}
        conn.sendall((json.dumps(bad) + "\n").encode("utf-8"))

        conn.close()
        srv.close()

    threading.Thread(target=dummy_server, daemon=True).start()
    assert ready_evt.wait(1.0), "Server did not become ready in time"

    client = ClientStub(default_timeout_s=1.0, max_retries=0)

    with pytest.raises(RpcRemoteError):
        client.invoke(
            target_host=host,
            target_port=port,
            correlation_id=str(uuid.uuid4()),
            method="x",
            args={},
            callback=CallbackSpec(host="127.0.0.1", port=9999, method="cb"),
        )


if __name__ == "__main__":
    import pytest as _pytest
    raise SystemExit(_pytest.main(["-q", __file__]))