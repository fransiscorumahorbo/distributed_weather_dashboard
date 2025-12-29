from __future__ import annotations
from dataclasses import dataclass
from typing import List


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

