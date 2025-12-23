from __future__ import annotations
from typing import Callable, Dict, Any, Optional
import socket
import threading

from rpc_message import RpcMessage
from client_stub import ClientStub

HandlerFn = Callable[[str, Dict[str, Any], Optional[Callable[[Any], None]]], None]


class Skeleton:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self._registry: Dict[str, HandlerFn] = {}
        self._server: Optional[socket.socket] = None
        self._running = False

    def register(self, method_name: str, handler: HandlerFn) -> None:
        self._registry[method_name] = handler
        print(f"[RPC Skeleton:{self.port}] registered method={method_name}")

    def start(self) -> None:
        self._running = True
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server.bind((self.host, self.port))
        self._server.listen(50)
        print(f"[RPC Skeleton:{self.port}] listening on {self.host}:{self.port}")

        while self._running:
            try:
                client_sock, addr = self._server.accept()
                t = threading.Thread(target=self._handle_client, args=(client_sock, addr), daemon=True)
                t.start()
            except OSError:
                break

    def stop(self) -> None:
        self._running = False
        if self._server:
            try:
                self._server.close()
            except OSError:
                pass

    def _handle_client(self, client_sock: socket.socket, addr) -> None:
        try:
            line = self._recv_line(client_sock)
            if not line:
                return

            msg = RpcMessage.from_json_line(line)
            print(f"[Skeleton:{self.port}] recv {msg.msg_type} corr={msg.correlation_id} from={addr}")

            if msg.msg_type == "REQUEST":
                self._handle_request(client_sock, msg)
                return

            if msg.msg_type in ("CALLBACK", "ERROR"):
                self._send(client_sock, RpcMessage(msg_type="ACK", correlation_id=msg.correlation_id, payload={"accepted": True}))
                return

            self._send(client_sock, RpcMessage(msg_type="ACK", correlation_id=msg.correlation_id, error="Unsupported msg_type"))

        except Exception as e:
            try:
                self._send(client_sock, RpcMessage(msg_type="ACK", correlation_id="unknown", error=str(e)))
            except Exception:
                pass
        finally:
            try:
                client_sock.close()
            except OSError:
                pass

    def _handle_request(self, client_sock: socket.socket, msg: RpcMessage) -> None:
        if not msg.method or msg.method not in self._registry:
            self._send(client_sock, RpcMessage(
                msg_type="ACK",
                correlation_id=msg.correlation_id,
                error=f"Method not found: {msg.method}"
            ))
            return

        # ACK = accepted
        self._send(client_sock, RpcMessage(
            msg_type="ACK",
            correlation_id=msg.correlation_id,
            payload={"accepted": True}
        ))

        handler = self._registry[msg.method]

        callback_fn = None
        if msg.reply_host and msg.reply_port:
            callback_fn = self._make_callback_sender(
                correlation_id=msg.correlation_id,
                reply_host=msg.reply_host,
                reply_port=msg.reply_port,
                method=msg.method,
            )

        t = threading.Thread(
            target=self._run_handler_safe,
            args=(handler, msg.correlation_id, msg.args or {}, callback_fn),
            daemon=True,
        )
        t.start()

    def _run_handler_safe(self, handler: HandlerFn, correlation_id: str, args: Dict[str, Any], callback_fn) -> None:
        try:
            handler(correlation_id, args, callback_fn)
        except Exception as e:
            if callback_fn:
                callback_fn({"error": str(e)})

    def _make_callback_sender(self, correlation_id: str, reply_host: str, reply_port: int, method: str):
        def _cb(payload: Any) -> None:
            try:
                stub = ClientStub(reply_host, reply_port)
                stub.send_callback(correlation_id=correlation_id, method=method, payload=payload, timeout_s=2.0)
            except Exception as e:
                print(f"[RPC Skeleton:{self.port}] callback send failed corr={correlation_id}: {e}")
        return _cb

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

    @staticmethod
    def _send(sock: socket.socket, msg: RpcMessage) -> None:
        sock.sendall(msg.to_json_line().encode("utf-8"))