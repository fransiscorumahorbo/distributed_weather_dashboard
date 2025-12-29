from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional, Literal
import json


# -----------------------------
# Callback Spec (in REQUEST)
# -----------------------------

@dataclass(frozen=True)
class CallbackSpec:
    """
    Wohin (Host/Port) und welche Methode (Name) beim Empfänger-Skeleton aufgerufen wird.
    """
    host: str
    port: int
    method: str


# -----------------------------
# Messages (REQUEST / CALLBACK)
# -----------------------------

@dataclass(frozen=True)
class RpcMessage:
    """
    Nur REQUEST oder CALLBACK.
    JSON newline-delimited (eine Message pro Zeile).
    """
    msg_type: Literal["REQUEST", "CALLBACK"]
    correlation_id: str          # eure request_id / correlation-id
    message_id: str              # unique pro send; für Retry-Dedupe
    method: str                  # bei REQUEST: remote method | bei CALLBACK: callback method
    args: Optional[Dict[str, Any]] = None         # REQUEST-Argumente
    payload: Optional[Any] = None                 # CALLBACK-Payload (Ergebnis)
    callback: Optional[CallbackSpec] = None       # nur bei REQUEST

    def to_json_line(self) -> str:
        def _encode(obj: Any) -> Any:
            if isinstance(obj, CallbackSpec):
                return asdict(obj)
            return obj

        d = asdict(self)
        # CallbackSpec korrekt serialisieren
        if self.callback is not None:
            d["callback"] = asdict(self.callback)

        return json.dumps(d, ensure_ascii=False) + "\n"

    @staticmethod
    def from_json_line(line: str) -> "RpcMessage":
        raw = json.loads(line)
        cb = raw.get("callback")
        if cb is not None:
            raw["callback"] = CallbackSpec(**cb)
        return RpcMessage(**raw)


# -----------------------------
# ACK / ERROR
# -----------------------------

@dataclass(frozen=True)
class RpcAck:
    msg_type: Literal["ACK"]
    correlation_id: str
    message_id: str

    def to_json_line(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False) + "\n"

    @staticmethod
    def from_json_line(line: str) -> "RpcAck":
        return RpcAck(**json.loads(line))


@dataclass(frozen=True)
class RpcError:
    msg_type: Literal["ERROR"]
    correlation_id: str
    message_id: str
    error: str

    def to_json_line(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False) + "\n"

    @staticmethod
    def from_json_line(line: str) -> "RpcError":
        return RpcError(**json.loads(line))