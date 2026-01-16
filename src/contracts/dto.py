from __future__ import annotations
from dataclasses import dataclass
from typing import List

@dataclass(frozen=True)
class AggregatedDTO:
    """
    Aggregiertes Ergebnis, das an Controller/View zurückgeht.
    """
    city: str
    country: str

    # Nur das lokale Datum der Stadt (vom Aggregator berechnet)
    local_date: str                 # z.B. "2025-12-29"

    time: List[str]                 # Länge 24
    temperature: List[float]        # Länge 24
    humidity: List[float]           # Länge 24
    precipitation: List[float]      # Länge 24

    sources: List[str]              # Quellen, die eingegangen sind
    partial: bool                   # true, wenn mindestens ein Provider fehlte/partial war


@dataclass(frozen=True)
class WeatherDataDTO:
    """
    Teil-Ergebnis aus einem Provider-Aufruf.
    Partial-Result wird NICHT als Flag modelliert.
    Wenn ein Provider ausfällt, liefert die Middleware stattdessen None zurück.
    """
    city: str
    country: str
    source: str
    time: List[str]                 # 24 ISO-Strings
    temperature: List[float]        # 24 Werte
    humidity: List[float]           # 24 Werte
    precipitation: List[float]      # 24 Werte
    local_date: str  # z.B. "2025-12-29"


@dataclass(frozen=True)
class WeatherRequestDTO:
    """
    Request-Objekt, das vom Controller bereits angereichert wurde.
    (local_date kommt vom RequestHandler, NICHT aus Middleware/Provider berechnet.)
    """
    city: str
    country: str
    lat: float
    lon: float
    timezone: str
    local_date: str  # z.B. "2025-12-23"

