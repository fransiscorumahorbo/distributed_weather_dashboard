from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional
import json


@dataclass
class RpcMessage:
    """
    Ein einziges Message-Format für:
      - REQUEST (Call)
      - ACK (optional)
      - CALLBACK (asynchrones Ergebnis)
      - ERROR (Fehlerpayload)

    JSON wird newline-delimited übertragen (eine Message pro Zeile).
    """
    msg_type: str                 # "REQUEST" | "ACK" | "CALLBACK" | "ERROR"
    correlation_id: str           # request_id / correlation id
    method: Optional[str] = None  # bei REQUEST / CALLBACK optional
    args: Optional[Dict[str, Any]] = None
    payload: Optional[Any] = None
    error: Optional[str] = None

    # Für Callback-Routing:
    reply_host: Optional[str] = None
    reply_port: Optional[int] = None

    def to_json_line(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False) + "\n"

    @staticmethod
    def from_json_line(line: str) -> "RpcMessage":
        data = json.loads(line)
        return RpcMessage(**data)