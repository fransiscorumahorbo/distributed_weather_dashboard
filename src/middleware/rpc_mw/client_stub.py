# src/middleware/rpc_mw/client_stub.py
from __future__ import annotations

import logging
import socket
import uuid
from dataclasses import is_dataclass, asdict
from typing import Any, Dict, Optional

from rpc_messages import RpcRequest, RpcResponse, RpcCallback, CallbackAddress, dumps_line, loads_line


class ClientStub:
    """
    Client-seitige RPC Middleware.
    - sendet REQUEST
    - wartet auf RESPONSE (ACK) und resendet bei fehlendem ACK
    - kann CALLBACK an ein reply_to schicken (für asynchrones Ergebnis)
    """

    def __init__(
        self,
        ack_timeout_s: float = 0.4,
        ack_retries: int = 2,
        connect_timeout_s: float = 0.4,
    ) -> None:
        self._log = logging.getLogger(self.__class__.__name__)
        self._ack_timeout_s = ack_timeout_s
        self._ack_retries = ack_retries
        self._connect_timeout_s = connect_timeout_s

    # ----------------------------
    # Public API
    # ----------------------------

    def invoke(
        self,
        host: str,
        port: int,
        method: str,
        args: Optional[Dict[str, Any]] = None,
        correlation_id: Optional[str] = None,
        reply_to: Optional[CallbackAddress] = None,
    ) -> RpcResponse:
        """
        Sendet REQUEST und erwartet nur ACK (RpcResponse).
        Wenn kein ACK kommt -> resend (ack_retries).
        """
        corr = correlation_id or str(uuid.uuid4())
        payload_args = self._normalize(args)

        req = RpcRequest(
            correlation_id=corr,
            method=method,
            args=payload_args,
            reply_to=reply_to,
        )

        last_error: Optional[str] = None

        for attempt in range(self._ack_retries + 1):
            try:
                self._log.info("[%s] RPC invoke -> %s:%s method=%s attempt=%d",
                               corr, host, port, method, attempt + 1)

                resp = self._send_and_wait_ack(host, port, req)

                if not resp.ack:
                    # ACK kam, aber negativ (Method not found etc.)
                    self._log.warning("[%s] RPC negative ACK error=%s", corr, resp.error)
                else:
                    self._log.info("[%s] RPC ACK received", corr)

                return resp

            except TimeoutError:
                last_error = "ACK timeout"
                self._log.warning("[%s] %s (resend)", corr, last_error)

            except OSError as exc:
                last_error = f"socket error: {exc}"
                self._log.warning("[%s] %s (resend)", corr, last_error)

        # nach allen Versuchen kein ACK
        return RpcResponse(correlation_id=corr, ack=False, error=last_error or "no ACK")

    def send_callback(
        self,
        reply_to: CallbackAddress,
        correlation_id: str,
        payload: Optional[Any] = None,
        error: Optional[str] = None,
    ) -> None:
        """
        Push-Ergebnis an den ursprünglichen Caller (CALLBACK).
        Kein ACK nötig (ihr könntet es ergänzen, aber meist reicht "fire-and-forget").
        """
        cb = RpcCallback(correlation_id=correlation_id, payload=self._normalize(payload), error=error)

        self._log.info("[%s] RPC CALLBACK -> %s:%s error=%s",
                       correlation_id, reply_to.host, reply_to.port, bool(error))

        self._send_one_way(reply_to.host, reply_to.port, cb)

    # ----------------------------
    # Internal helpers
    # ----------------------------

    def _send_and_wait_ack(self, host: str, port: int, req: RpcRequest) -> RpcResponse:
        data = dumps_line(req).encode("utf-8")

        with socket.create_connection((host, port), timeout=self._connect_timeout_s) as s:
            s.settimeout(self._ack_timeout_s)
            s.sendall(data)

            # Wir erwarten genau eine Zeile RESPONSE (ACK)
            line = self._recv_line(s)
            msg = loads_line(line)

            if not isinstance(msg, RpcResponse):
                raise RuntimeError(f"Expected RpcResponse, got {type(msg)}")

            return msg

    def _send_one_way(self, host: str, port: int, msg_obj: Any) -> None:
        data = dumps_line(msg_obj).encode("utf-8")
        with socket.create_connection((host, port), timeout=self._connect_timeout_s) as s:
            s.settimeout(self._connect_timeout_s)
            s.sendall(data)

    def _recv_line(self, s: socket.socket) -> str:
        buf = bytearray()
        while True:
            chunk = s.recv(1)
            if not chunk:
                raise TimeoutError("connection closed before newline")
            if chunk == b"\n":
                return buf.decode("utf-8")
            buf.extend(chunk)

    def _normalize(self, obj: Any) -> Any:
        """
        Macht Args/DTOs JSON-serialisierbar.
        - dataclass -> dict
        - dict/list/str/float/... bleiben
        """
        if obj is None:
            return None
        if is_dataclass(obj):
            return asdict(obj)
        if isinstance(obj, dict):
            return {k: self._normalize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [self._normalize(x) for x in obj]
        return obj