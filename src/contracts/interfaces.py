from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional

from src.contracts.dto import AggregatedDTO, WeatherDataDTO, WeatherRequestDTO


class RequestHandlerCallback(ABC):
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


class IRequestHandler(ABC):
    """
    Port der View Richtung Controller.

    WICHTIG: void/asynchron:
    - Die View ruft an
    - Der Controller liefert später per RequestHandlerCallback zurück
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
        callback: RequestHandlerCallback,
    ) -> None:
        """
        Startet die Aggregation (asynchron).
        Rückgabe erfolgt später über callback.on_aggregated_weather_ready(...).
        """
        raise NotImplementedError


class WDPCallback(ABC):
    """
    Callback für den WDP (WeatherDataProvider).
    Der Aufrufer (z.B. Controller oder ein RPC-Skeleton-Stub) bekommt darüber
    später das Ergebnis (oder None) zurück.
    """

    @abstractmethod
    def on_weather_ready(
        self,
        *,
        request_id: str,
        api_id: int,
        result: Optional[WeatherDataDTO],
        error: Optional[str] = None,
    ) -> None:
        """
        result:
          - WeatherDataDTO => Erfolg
          - None => Provider unreachable / Circuit open / Fehler (siehe error)
        error:
          - None bei Erfolg
          - string bei Fehlern (z.B. "timeout", "unreachable", "internal")
        """
        raise NotImplementedError


class IWDP(ABC):
    """
    Port Richtung WeatherDataProvider (WDP).
    Wichtig: asynchron/void -> Ergebnis kommt später über WDPCallback.
    """

    @abstractmethod
    def get_weather(
        self,
        *,
        request: WeatherRequestDTO,
        request_id: str,
        api_id: int,
        callback: WDPCallback,
    ) -> None:
        """
        Startet den Fetch für genau EIN api_id (1..3).
        Rückgabe erfolgt später über callback.on_weather_ready(...).
        """
        raise NotImplementedError


class AggregatorCallback(ABC):
    """
    Callback, das der Aggregator aufruft, wenn er fertig ist.
    """

    @abstractmethod
    def on_aggregated_result(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        """
        result:
          - AggregatedDTO => Erfolg (partial kann im DTO stehen)
          - None => alle 3 Provider waren effektiv nicht nutzbar (unreachable/invalid)

        error:
          - None bei Erfolg
          - sonst z.B. "unreachable", "invalid_times", "internal"
        """
        raise NotImplementedError


class IAggregator(ABC):
    """
    Aggregator-Port: rein fachliche Aggregation.
    Kennt keinen WDP, keine Middleware.
    """

    @abstractmethod
    def aggregate(
        self,
        *,
        request_id: str,
        dto1: Optional[WeatherDataDTO],
        dto2: Optional[WeatherDataDTO],
        dto3: Optional[WeatherDataDTO],
        callback: AggregatorCallback,
    ) -> None:
        """
        Void/asynchrones Callback-Pattern:
        - Aggregator gibt nichts zurück (void)
        - liefert Ergebnis per callback.on_aggregated_result(...)
        """
        raise NotImplementedError