from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional

from src.contracts.dto import WeatherRequestDTO, WeatherDataDTO
from src.middleware.rpc_mw.rpc_protocol import CallbackSpec


@dataclass
class RequestState:
    request_id: str
    view_callback: CallbackSpec
    request: WeatherRequestDTO

    created_at: float
    deadline_at: float

    # collected WDP callbacks (api_id -> dto/error)
    wdp_results: Dict[int, Optional[WeatherDataDTO]] = field(default_factory=dict)
    wdp_errors: Dict[int, Optional[str]] = field(default_factory=dict)

    aggregation_started: bool = False
    responded: bool = False