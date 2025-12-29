from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.contracts.dto import AggregatedDTO, WeatherDataDTO, WeatherRequestDTO


class IViewCallback(ABC):
    """
    Callback-Interface der View.
    Der Controller ruft das auf,
    sobald das Ergebnis fertig ist.
    """

    @abstractmethod
    def on_aggregated_weather_ready(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        """
        result:
          - AggregatedDTO => Erfolg (auch partial kann innerhalb des DTOs markiert sein)
          - None => "alle APIs unreachable" ODER Fehlerfall (siehe error)
        error:
          - None bei Erfolg
          - string bei Fehlern (z.B. "timeout", "unreachable", "internal")
        """
        raise NotImplementedError


class IController(ABC):
    """
    Port der View Richtung Controller.

    WICHTIG: void/asynchron:
    - Die View ruft an
    - Der Controller liefert später per IViewCallback zurück
    """

    @abstractmethod
    def get_aggregated_weather(
        self,
        *,
        request_id: str,
        city: str,
        country: str,
        lat: float,
        lon: float,
        callback: IViewCallback,
    ) -> None:
        """
        Startet die Aggregation (asynchron).
        Rückgabe erfolgt später über callback.on_aggregated_weather_ready(...).
        """
        raise NotImplementedError


class IWDP(ABC):
    @abstractmethod
    def get_weather(self, request: WeatherRequestDTO, request_id: str, api_id: int) -> Optional[WeatherDataDTO]:
        pass