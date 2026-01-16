from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
import threading

from src.contracts.interfaces import RequestHandlerCallback


@dataclass
class RequestState:
    request_id: str
    view_callback: RequestHandlerCallback
    created_at: float
    deadline_at: float

    aggregation_started: bool = False
    responded: bool = False

    # so das wir den Übergreifenden Timeout Timer bei Erfolg stoppen können
    timeout_timer: Optional[threading.Timer] = None