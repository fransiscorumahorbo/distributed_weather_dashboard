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