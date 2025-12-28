# src/middleware/rpc_mw/skeleton.py
from __future__ import annotations

import logging
import socketserver
import threading
from dataclasses import is_dataclass, asdict
from typing import Any, Callable, Dict, Optional

from client_stub import ClientStub
from rpc_messages import RpcRequest, RpcResponse, RpcCallback, CallbackAddress, dumps_line, loads_line


RequestHandlerFn = Callable[[str, Dict[str, Any]], Any]
CallbackHandlerFn = Callable[[str, Any, Optional[str]], None]


class Skeleton:
    """
    Server-seitige RPC Middleware.
    - nimmt REQUEST an
    - sendet sofort RESPONSE (ACK)
    - führt Methode in Background-Thread aus
    - sendet Ergebnis später als CALLBACK an reply_to
    """

    def __init__(
        self,
        host: str,
        port: int,
        client_stub: Optional[ClientStub] = None,
    ) -> None:
        self._host = host
        self._port = port
        self._log = logging.getLogger(self.__class__.__name__)

        self._registry: Dict[str, RequestHandlerFn] = {}
        self._on_callback: Optional[CallbackHandlerFn] = None

        self._client = client_stub or ClientStub()
        self._server: Optional[socketserver.ThreadingTCPServer] = None
        self._thread: Optional[threading.Thread] = None

    # ----------------------------
    # Registration
    # ----------------------------

    def register(self, method_name: str, fn: RequestHandlerFn) -> None:
        """
        fn(correlation_id, args_dict) -> result
        result wird später per CALLBACK zurückgeschickt.
        """
        self._registry[method_name] = fn
        self._log.info("Registered method: %s", method_name)

    def register_callback_handler(self, fn: CallbackHandlerFn) -> None:
        """
        Wenn dieses Skeleton auch CALLBACKs empfangen soll (für den Caller-Pod):
        fn(correlation_id, payload, error)
        """
        self._on_callback = fn
        self._log.info("Registered callback handler")

    # ----------------------------
    # Lifecycle
    # ----------------------------

    def start(self) -> None:
        if self._server is not None:
            return

        skel = self

        class Handler(socketserver.StreamRequestHandler):
            def handle(self) -> None:
                try:
                    line = self.rfile.readline().decode("utf-8")
                    if not line:
                        return

                    msg = loads_line(line)

                    # REQUEST: sofort ACK, dann async ausführen + callback
                    if isinstance(msg, RpcRequest):
                        skel._handle_request(msg, self.wfile)
                        return

                    # CALLBACK: an lokalen callback-handler weiterreichen
                    if isinstance(msg, RpcCallback):
                        skel._handle_callback(msg, self.wfile)
                        return

                    # RESPONSE wird serverseitig normalerweise nicht empfangen
                    skel._log.warning("Unexpected message type: %s", type(msg))

                except Exception as exc:
                    skel._log.exception("Skeleton handler error: %s", exc)

        class ThreadingServer(socketserver.ThreadingTCPServer):
            allow_reuse_address = True

        self._server = ThreadingServer((self._host, self._port), Handler)

        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

        self._log.info("Skeleton started on %s:%s", self._host, self._port)

    def stop(self) -> None:
        if self._server is None:
            return
        self._server.shutdown()
        self._server.server_close()
        self._server = None
        self._log.info("Skeleton stopped")

    # ----------------------------
    # Internals
    # ----------------------------

    def _handle_request(self, req: RpcRequest, wfile) -> None:
        corr = req.correlation_id
        method = req.method
        args = req.args or {}

        self._log.info("[%s] REQUEST received method=%s", corr, method)

        fn = self._registry.get(method)
        if fn is None:
            resp = RpcResponse(correlation_id=corr, ack=False, error=f"method not found: {method}")
            wfile.write(dumps_line(resp).encode("utf-8"))
            wfile.flush()
            self._log.warning("[%s] method not found: %s", corr, method)
            return

        # ACK sofort zurück (damit Caller nicht blockiert)
        resp = RpcResponse(correlation_id=corr, ack=True, error=None)
        wfile.write(dumps_line(resp).encode("utf-8"))
        wfile.flush()
        self._log.info("[%s] ACK sent", corr)

        # Danach: Business-Logik async ausführen + callback pushen
        t = threading.Thread(
            target=self._execute_and_callback,
            args=(corr, fn, args, req.reply_to),
            daemon=True,
        )
        t.start()

    def _execute_and_callback(
        self,
        correlation_id: str,
        fn: RequestHandlerFn,
        args: Dict[str, Any],
        reply_to: Optional[CallbackAddress],
    ) -> None:
        # Wenn kein reply_to angegeben ist, kann man trotzdem rechnen,
        # aber man weiß nicht wohin pushen -> loggen.
        try:
            self._log.info("[%s] executing method...", correlation_id)
            result = fn(correlation_id, args)
            payload = self._normalize(result)

            if reply_to is None:
                self._log.warning("[%s] finished but no reply_to -> cannot callback", correlation_id)
                return

            self._client.send_callback(reply_to, correlation_id, payload=payload, error=None)
            self._log.info("[%s] callback sent", correlation_id)

        except Exception as exc:
            self._log.exception("[%s] execution failed: %s", correlation_id, exc)
            if reply_to is not None:
                try:
                    self._client.send_callback(reply_to, correlation_id, payload=None, error=str(exc))
                except Exception:
                    self._log.exception("[%s] callback send failed", correlation_id)

    def _handle_callback(self, cb: RpcCallback, wfile) -> None:
        corr = cb.correlation_id
        self._log.info("[%s] CALLBACK received error=%s", corr, bool(cb.error))

        # Optional: ACK auf CALLBACK (ihr könnt das weglassen; hier senden wir keins)
        if self._on_callback is not None:
            try:
                self._on_callback(corr, cb.payload, cb.error)
            except Exception as exc:
                self._log.exception("[%s] on_callback failed: %s", corr, exc)

    def _normalize(self, obj: Any) -> Any:
        if obj is None:
            return None
        if is_dataclass(obj):
            return asdict(obj)
        if isinstance(obj, dict):
            return {k: self._normalize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._normalize(x) for x in obj]
        return obj