from __future__ import annotations
from typing import Any, Dict, Optional
import socket
import time

from rpc_message import RpcMessage


class ClientStub:
    """
    Client-seitige RPC-Komponente:
    - sendet REQUEST
    - wartet auf ACK (verpflichtend)
    - falls kein ACK kommt: resend nach kurzer Wartezeit (Timer)
    """

    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port

    def send_request_with_ack_retry(
        self,
        *,
        correlation_id: str,
        method: str,
        args: Dict[str, Any],
        reply_host: str,
        reply_port: int,
        ack_timeout_s: float = 0.4,
        max_retries: int = 2,
        retry_delay_s: float = 0.2,
    ) -> RpcMessage:
        """
        Sendet REQUEST und erwartet ACK.
        Wenn ACK nicht kommt, wird nach retry_delay_s erneut gesendet (max_retries).

        Rückgabe:
          - das ACK (RpcMessage msg_type="ACK")
        Fehler:
          - RuntimeError nach Ausschöpfen aller Retries
        """
        req = RpcMessage(
            msg_type="REQUEST",
            correlation_id=correlation_id,
            method=method,
            args=args,
            reply_host=reply_host,
            reply_port=reply_port,
        )

        last_err: Optional[str] = None

        # total attempts = 1 + max_retries
        for attempt in range(1, max_retries + 2):
            try:
                ack = self._send_and_wait_for_ack(req, ack_timeout_s=ack_timeout_s)

                # ACK muss msg_type=ACK sein
                if ack.msg_type != "ACK":
                    last_err = f"Expected ACK, got {ack.msg_type}"
                elif ack.error:
                    # Server hat Request gesehen, aber rejected (Method not found etc.)
                    raise RuntimeError(f"RPC rejected (corr={correlation_id}): {ack.error}")
                else:
                    return ack

            except (socket.timeout, TimeoutError) as e:
                last_err = f"ACK timeout (attempt {attempt}/{max_retries + 2}): {e}"
            except OSError as e:
                last_err = f"Socket error (attempt {attempt}/{max_retries + 2}): {e}"

            # wenn noch Versuche übrig sind: kurzer Timer (Sleep) und resend
            if attempt <= max_retries + 1:
                time.sleep(retry_delay_s)

        raise RuntimeError(
            f"RPC ACK not received after {max_retries + 2} attempts "
            f"(corr={correlation_id}, method={method}). Last error: {last_err}"
        )

    def send_callback(
        self,
        *,
        correlation_id: str,
        method: str,
        payload: Any,
        timeout_s: float = 2.0,
    ) -> Optional[RpcMessage]:

        cb = RpcMessage(
            msg_type="CALLBACK",
            correlation_id=correlation_id,
            method=method,
            payload=payload,
        )
        return self._send_message(cb, timeout_s=timeout_s)

    def _send_and_wait_for_ack(self, req: RpcMessage, ack_timeout_s: float) -> RpcMessage:
        with socket.create_connection((self.host, self.port), timeout=ack_timeout_s) as sock:
            sock.settimeout(ack_timeout_s)
            sock.sendall(req.to_json_line().encode("utf-8"))

            line = self._recv_line(sock)
            if not line:
                raise TimeoutError("Empty response while waiting for ACK")
            return RpcMessage.from_json_line(line)

    def _send_message(self, msg: RpcMessage, timeout_s: float) -> Optional[RpcMessage]:
        with socket.create_connection((self.host, self.port), timeout=timeout_s) as sock:
            sock.settimeout(timeout_s)
            sock.sendall(msg.to_json_line().encode("utf-8"))
            try:
                line = self._recv_line(sock)
                if not line:
                    return None
                return RpcMessage.from_json_line(line)
            except socket.timeout:
                return None

    @staticmethod
    def _recv_line(sock: socket.socket) -> str:
        data = bytearray()
        while True:
            b = sock.recv(1)
            if not b:
                break
            data += b
            if b == b"\n":
                break
        return data.decode("utf-8")