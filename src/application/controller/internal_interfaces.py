from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.contracts.dto import WeatherRequestDTO, WeatherDataDTO


class IWDPFacadeCallback(ABC):
    """
    Controller-intern:
    WDPFacade -> RequestHandler
    """

    @abstractmethod
    def on_wdp_results_ready(
        self,
        *,
        request_id: str,
        dto1: Optional[WeatherDataDTO],
        dto2: Optional[WeatherDataDTO],
        dto3: Optional[WeatherDataDTO],
    ) -> None:
        raise NotImplementedError


class IWDPFacade(ABC):
    """
    Controller-intern:
    RequestHandler -> WDPFacade
    """

    @abstractmethod
    def get_all_weather(
        self,
        *,
        request_id: str,
        request: WeatherRequestDTO,
        callback: IWDPFacadeCallback,
    ) -> None:
        raise NotImplementedError