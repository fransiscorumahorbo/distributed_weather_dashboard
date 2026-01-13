from __future__ import annotations

import socket
import threading
import time
import logging
from typing import Any, Callable, Dict, Optional

from .rpc_protocol import RpcMessage, RpcAck, RpcError

log = logging.getLogger("RPC_Skeleton")


class _SeenMessageCache:
    """
    Dedupe für Retries (message_id).
    TTL reicht: "kurz" genügt (z.B. 60s).
    """
    def __init__(self, ttl_s: int = 60) -> None:
        self._ttl_s = ttl_s
        self._lock = threading.Lock()
        self._seen: Dict[str, float] = {}  # message_id -> expire_ts

    def seen(self, message_id: str) -> bool:
        now = time.time()
        with self._lock:
            self._cleanup_locked(now)
            return message_id in self._seen

    def mark(self, message_id: str) -> None:
        now = time.time()
        with self._lock:
            self._cleanup_locked(now)
            self._seen[message_id] = now + self._ttl_s

    def _cleanup_locked(self, now: float) -> None:
        dead = [mid for mid, exp in self._seen.items() if exp <= now]
        for mid in dead:
            self._seen.pop(mid, None)


class Skeleton:
    """
    Server-seitige Middleware:
    - empfängt REQUEST oder CALLBACK
    - sendet sofort ACK (oder ERROR)
    - ruft registrierte Callables auf (void), aber NICHT als Response!
      => Ergebnis geht später über CALLBACK (von der Application via ClientStub)
    """

    def __init__(self, host: str, port: int) -> None:
        self._host = host
        self._port = port
        self._registry: Dict[str, Callable[[RpcMessage], None]] = {}
        self._server_socket: Optional[socket.socket] = None
        self._running = False
        self._seen = _SeenMessageCache(ttl_s=60)

    def register(self, method_name: str, fn: Callable[[RpcMessage], None]) -> None:
        """
        ApplicationStub registriert hier void-Funktionen.

        fn bekommt die komplette RpcMessage:
          - msg.args (bei REQUEST)
          - msg.payload (bei CALLBACK)
          - msg.callback (bei REQUEST)
          - correlation_id etc.
        """
        self._registry[method_name] = fn
        log.info("[Skeleton] registered method=%s", method_name)

    def start(self) -> None:
        self._running = True
        self._server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server_socket.bind((self._host, self._port))
        self._server_socket.listen(50)

        log.info("[Skeleton] listening on %s:%d", self._host, self._port)

        while self._running:
            try:
                conn, addr = self._server_socket.accept()
                t = threading.Thread(target=self._handle_client, args=(conn, addr), daemon=True)
                t.start()
            except OSError:
                # socket closed
                break

    def stop(self) -> None:
        self._running = False
        if self._server_socket:
            try:
                self._server_socket.close()
            except Exception:
                pass

    # -----------------------------
    # Internals
    # -----------------------------

    def _handle_client(self, conn: socket.socket, addr: Any) -> None:
        try:
            line = self._recv_line(conn)
            if not line:
                return

            msg = RpcMessage.from_json_line(line)
            log.info(
                "[%s] RX %s method=%s message_id=%s from=%s",
                msg.correlation_id, msg.msg_type, msg.method, msg.message_id, addr
            )

            # Dedupe: falls retry => nur ACK, nicht nochmal ausführen
            if self._seen.seen(msg.message_id):
                ack = RpcAck(msg_type="ACK", correlation_id=msg.correlation_id, message_id=msg.message_id)
                conn.sendall(ack.to_json_line().encode("utf-8"))
                log.info("[%s] DUPLICATE message_id=%s -> ACK only", msg.correlation_id, msg.message_id)
                return

            # mark as seen
            self._seen.mark(msg.message_id)

            # method exists?
            fn = self._registry.get(msg.method)
            if fn is None:
                err = RpcError(
                    msg_type="ERROR",
                    correlation_id=msg.correlation_id,
                    message_id=msg.message_id,
                    error=f"Method not found: {msg.method}",
                )
                conn.sendall(err.to_json_line().encode("utf-8"))
                log.warning("[%s] method not found: %s", msg.correlation_id, msg.method)
                return

            # Immediately ACK
            ack = RpcAck(msg_type="ACK", correlation_id=msg.correlation_id, message_id=msg.message_id)
            conn.sendall(ack.to_json_line().encode("utf-8"))
            log.info("[%s] TX ACK message_id=%s", msg.correlation_id, msg.message_id)

            # Execute void method asynchronously (don’t block caller)
            threading.Thread(
                target=self._safe_invoke,
                args=(fn, msg),
                daemon=True
            ).start()

        except Exception as exc:
            # If something blows up before ACK, try to ERROR
            try:
                # best-effort parse correlation/message ids
                import json
                raw = json.loads(line) if "line" in locals() else {}
                corr = str(raw.get("correlation_id", ""))
                mid = str(raw.get("message_id", ""))
                err = RpcError(msg_type="ERROR", correlation_id=corr, message_id=mid, error=str(exc))
                conn.sendall(err.to_json_line().encode("utf-8"))
            except Exception:
                pass
            log.exception("client handling failed: %s", exc)
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def _safe_invoke(self, fn: Callable[[RpcMessage], None], msg: RpcMessage) -> None:
        try:
            fn(msg)  # void
        except Exception as exc:
            # Wichtig: hier wird NICHT das Ergebnis zurückgeschickt.
            # Fehlerbehandlung passiert in der Application.
            log.exception("[%s] method=%s crashed: %s", msg.correlation_id, msg.method, exc)

    def _recv_line(self, conn: socket.socket, max_bytes: int = 1024 * 1024) -> str:
        f = conn.makefile("rb")
        line = f.readline(max_bytes + 1)

        if not line:
            return ""

        if len(line) > max_bytes and not line.endswith(b"\n"):
            raise ValueError(f"RPC line too long (>{max_bytes} bytes)")

        return line.decode("utf-8", errors="replace").rstrip("\n")