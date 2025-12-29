from __future__ import annotations

from dataclasses import dataclass
from typing import List, Protocol, runtime_checkable, Optional


# -----------------------------
# DTOs
# -----------------------------

@dataclass(frozen=True)
class WeatherDataDTO:
    """
    Teil-Ergebnis aus einem WeatherDataProvider-Aufruf.
    """
    city: str
    country: str
    source: str
    time: List[str]                 # ISO-Strings, z.B. ["2025-11-12T00:00", ...] Länge 24
    temperature: List[float]        # Länge 24
    humidity: List[float]           # Länge 24
    precipitation: List[float]      # Länge 24


@dataclass(frozen=True)
class AggregatedDTO:
    """
    Aggregiertes Ergebnis, das an Controller/View zurückgeht.
    """
    city: str
    country: str
    timestamp: str                  # Zeitpunkt der Aggregation (ISO)
    time: List[str]                 # Länge 24
    temperature: List[float]        # aggregiert Länge 24
    humidity: List[float]           # aggregiert Länge 24
    precipitation: List[float]      # aggregiert Länge 24
    sources: List[str]              # Quellen, die eingegangen sind
    partial: bool                   # true, wenn mindestens ein Provider fehlte/partial war


# -----------------------------
# Callback-Port (Port/Interface)
# -----------------------------

@runtime_checkable
class IAggregationCallback(Protocol):
    def on_aggregated(self, request_id: str, result: AggregatedDTO) -> None:
        """
        Wird vom Aggregator aufgerufen, sobald das aggregierte Ergebnis vorliegt.
        """
        ...


# -----------------------------
# Aggregator-Port (Interface)
# -----------------------------

@runtime_checkable
class IAggregator(Protocol):
    def aggregate(
        self,
        request_id: str,
        weather_parts: List[Optional[WeatherDataDTO]],
        callback: IAggregationCallback,
    ) -> AggregatedDTO:
        """
        Aggregiert die Wetterdaten und liefert:
        - synchron: Rückgabewert (AggregatedDTO)
        - asynchron: callback.on_aggregated(request_id, AggregatedDTO)

        Hinweis: Ihr wollt beides. Das ist okay als Start.
        Später könnt ihr entscheiden, ob ihr nur Callback ODER nur Return nutzt.
        """
        ...


# -----------------------------
# Factory-Port (Interface)
# -----------------------------

@runtime_checkable
class IAggregatorFactory(Protocol):
    def create(self) -> IAggregator:
        """Erzeugt ein Aggregator-Objekt gemäß Konfiguration."""
        ...