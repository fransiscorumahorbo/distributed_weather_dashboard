from __future__ import annotations

from dataclasses import dataclass, asdict, is_dataclass
from typing import Any, Dict, Optional, Literal, Union
import json


# -----------------------------
# Helper: json encode/decode
# -----------------------------

def _to_dict(obj: Any) -> Dict[str, Any]:
    if is_dataclass(obj):
        return asdict(obj)
    raise TypeError(f"Cannot serialize type: {type(obj)}")


def dumps_line(obj: Any) -> str:
    """Serialize a dataclass message as one newline-delimited JSON line."""
    return json.dumps(_to_dict(obj), ensure_ascii=False) + "\n"


def loads_line(line: str) -> Union["RpcRequest", "RpcResponse", "RpcCallback"]:
    """Parse one newline-delimited JSON line into the correct message type."""
    data = json.loads(line)
    kind = data.get("kind")

    if kind == "REQUEST":
        # reply_to is nested
        rt = data.get("reply_to")
        if rt is not None:
            data["reply_to"] = CallbackAddress(**rt)
        return RpcRequest(**data)

    if kind == "RESPONSE":
        return RpcResponse(**data)

    if kind == "CALLBACK":
        return RpcCallback(**data)

    raise ValueError(f"Unknown RPC message kind: {kind}")


# -----------------------------
# Message types
# -----------------------------

@dataclass(frozen=True)
class CallbackAddress:
    host: str
    port: int


@dataclass
class RpcRequest:
    """
    RPC Call:
      - method + args
      - correlation_id (request_id)
      - reply_to: wohin der Server später das Ergebnis pushen soll (Callback)
    """
    kind: Literal["REQUEST"] = "REQUEST"
    correlation_id: str = ""
    method: str = ""
    args: Optional[Dict[str, Any]] = None
    reply_to: Optional[CallbackAddress] = None


@dataclass
class RpcResponse:
    """
    RPC ACK/Response:
      - ack=True bedeutet: "Request angenommen/verstanden"
      - error optional: z.B. "method not found" oder "invalid payload"
    """
    kind: Literal["RESPONSE"] = "RESPONSE"
    correlation_id: str = ""
    ack: bool = True
    error: Optional[str] = None


@dataclass
class RpcCallback:
    """
    Asynchrones Ergebnis (Push zurück zum Caller):
      - payload ist das Business-Ergebnis (DTO/Dict/...)
      - error optional falls Fehler statt Ergebnis
    """
    kind: Literal["CALLBACK"] = "CALLBACK"
    correlation_id: str = ""
    payload: Optional[Any] = None
    error: Optional[str] = None