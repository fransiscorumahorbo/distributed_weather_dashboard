from __future__ import annotations

import socket
import time
import uuid
import logging
from typing import Any, Dict, Optional

from .rpc_protocol import RpcMessage, RpcAck, RpcError, CallbackSpec

log = logging.getLogger("RPC_ClientStub")


class AckTimeout(RuntimeError):
    pass


class RpcRemoteError(RuntimeError):
    pass


class ClientStub:
    """
    Client-seitige Middleware:
    - sendet REQUEST oder CALLBACK an ein Skeleton (host/port)
    - wartet IMMER auf ACK (oder ERROR)
    - bei fehlendem ACK: Retry + dedupe über message_id
    """

    def __init__(
        self,
        default_timeout_s: float = 1.0,
        max_retries: int = 2,
        backoff_s: float = 0.2,
    ) -> None:
        self._timeout_s = default_timeout_s
        self._max_retries = max_retries
        self._backoff_s = backoff_s

    # -----------------------------
    # High-level: REQUEST
    # -----------------------------

    def invoke(
            self,
            target_host: str,
            target_port: int,
            correlation_id: str,
            method: str,
            args: dict,
            callback: CallbackSpec,
    ) -> RpcAck:
        # invoke = REQUEST senden + ACK abwarten
        return self.send_request(
            target_host=target_host,
            target_port=target_port,
            correlation_id=correlation_id,
            method=method,
            args=args,
            callback=callback,
        )

    def send_request(
        self,
        *,
        target_host: str,
        target_port: int,
        correlation_id: str,
        method: str,
        args: Dict[str, Any],
        callback: CallbackSpec,
    ) -> RpcAck:
        """
        REQUEST ist void => es kommt nur ACK/ERROR zurück.
        """
        msg = RpcMessage(
            msg_type="REQUEST",
            correlation_id=correlation_id,
            message_id=str(uuid.uuid4()),
            method=method,
            args=args,
            callback=callback,
        )
        return self._send_with_ack(target_host, target_port, msg)

    # -----------------------------
    # High-level: CALLBACK
    # -----------------------------

    def invoke_callback(
            self,
            *,
            target_host: str,
            target_port: int,
            correlation_id: str,
            callback_method: str,
            payload: Any,
    ) -> RpcAck:
        # invoke_callback = CALLBACK senden + ACK abwarten
        return self.send_callback(
            target_host=target_host,
            target_port=target_port,
            correlation_id=correlation_id,
            callback_method=callback_method,
            payload=payload,
        )

    def send_callback(
        self,
        *,
        target_host: str,
        target_port: int,
        correlation_id: str,
        callback_method: str,
        payload: Any,
    ) -> RpcAck:
        """
        CALLBACK an Skeleton des ursprünglichen Senders.
        """
        msg = RpcMessage(
            msg_type="CALLBACK",
            correlation_id=correlation_id,
            message_id=str(uuid.uuid4()),
            method=callback_method,
            payload=payload,
        )
        return self._send_with_ack(target_host, target_port, msg)

    # -----------------------------
    # Core transport: send + wait ACK
    # -----------------------------

    def _send_with_ack(self, host: str, port: int, msg: RpcMessage) -> RpcAck:
        last_err: Optional[Exception] = None

        for attempt in range(self._max_retries + 1):
            try:
                if attempt > 0:
                    time.sleep(self._backoff_s * attempt)

                log.info(
                    "[%s] SEND %s method=%s message_id=%s attempt=%d/%d -> %s:%d",
                    msg.correlation_id, msg.msg_type, msg.method, msg.message_id,
                    attempt + 1, self._max_retries + 1, host, port
                )

                with socket.create_connection((host, port), timeout=self._timeout_s) as s:
                    s.settimeout(self._timeout_s)

                    # send
                    data = msg.to_json_line().encode("utf-8")
                    s.sendall(data)

                    # receive ACK/ERROR (one line)
                    line = self._recv_line(s)
                    if not line:
                        raise AckTimeout("No ACK received (empty response)")

                    # parse based on msg_type field
                    obj = self._parse_ack_or_error(line)
                    if isinstance(obj, RpcError):
                        raise RpcRemoteError(obj.error)

                    # ACK
                    ack: RpcAck = obj
                    log.info(
                        "[%s] GOT ACK message_id=%s",
                        ack.correlation_id, ack.message_id
                    )
                    return ack

            except (socket.timeout, AckTimeout) as exc:
                last_err = exc
                log.warning(
                    "[%s] ACK TIMEOUT for message_id=%s (attempt %d/%d)",
                    msg.correlation_id, msg.message_id, attempt + 1, self._max_retries + 1
                )
                # retry
            except RpcRemoteError as exc:
                # Remote ERROR => nicht retryen (typisch)
                log.error("[%s] REMOTE ERROR: %s", msg.correlation_id, exc)
                raise
            except Exception as exc:
                last_err = exc
                log.exception("[%s] SEND FAILED: %s", msg.correlation_id, exc)
                # retry (optional)

        raise AckTimeout(
            f"ACK not received after retries. last_error={last_err}"
        )

    def _recv_line(self, sock: socket.socket) -> str:
        buf = bytearray()
        while True:
            ch = sock.recv(1)
            if not ch:
                break
            if ch == b"\n":
                break
            buf.extend(ch)
        return buf.decode("utf-8", errors="replace")

    def _parse_ack_or_error(self, line: str) -> RpcAck | RpcError:
        import json
        raw = json.loads(line)
        t = raw.get("msg_type")
        if t == "ACK":
            return RpcAck(**raw)
        if t == "ERROR":
            return RpcError(**raw)
        # unexpected
        return RpcError(
            msg_type="ERROR",
            correlation_id=str(raw.get("correlation_id", "")),
            message_id=str(raw.get("message_id", "")),
            error=f"Unexpected response type: {t}",
        )