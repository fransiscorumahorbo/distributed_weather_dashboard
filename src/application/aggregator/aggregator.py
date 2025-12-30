from __future__ import annotations

import logging
import math
from typing import List, Optional

from src.contracts.dto import AggregatedDTO
from src.contracts.interfaces import IAggregator, IAggregatorCallback
from src.contracts.dto import WeatherDataDTO

log = logging.getLogger("Aggregator")


class Aggregator(IAggregator):
    """
    Rein fachliche Aggregation von bis zu 3 WeatherDataDTOs.

    Regeln:
    - Wenn alle 3 DTOs None/ungültig => result=None (=> "alle unreachable")
    - partial = True, sobald mindestens einer fehlt/ungültig ist
    - sources enthält nur Quellen der gültigen DTOs
    - times müssen Stunden 00..23 enthalten (24 Einträge)
      -> wenn ein DTO das nicht erfüllt, wird es wie "None" behandelt (partial)
    - Aggregation: pro Stunde Mittelwert über alle vorhandenen Provider-Werte (NaN wird ignoriert)
    """

    def aggregate(
        self,
        *,
        request_id: str,
        dto1: Optional[WeatherDataDTO],
        dto2: Optional[WeatherDataDTO],
        dto3: Optional[WeatherDataDTO],
        callback: IAggregatorCallback,
    ) -> None:
        # 1) DTOs sammeln und validieren (time 0..23)
        dtos_raw: List[Optional[WeatherDataDTO]] = [dto1, dto2, dto3]
        valid: List[WeatherDataDTO] = []
        invalid_count = 0

        for dto in dtos_raw:
            if dto is None:
                invalid_count += 1
                continue

            if not self._times_are_0_to_23(dto.time):
                log.warning(
                    "[%s] invalid time-axis from source=%s -> treating as missing",
                    request_id, dto.source
                )
                invalid_count += 1
                continue

            valid.append(dto)

        # 2) Wenn gar nichts da ist -> all unreachable
        if not valid:
            callback.on_aggregated_result(
                request_id=request_id,
                result=None,
                error="unreachable",
            )
            return

        # 3) Basisdaten (city/country/local_date) aus erstem gültigen DTO
        city = valid[0].city
        country = valid[0].country
        local_date = valid[0].local_date

        # optional: warnen, wenn andere DTOs abweichen (kein hartes Fail)
        for dto in valid[1:]:
            if dto.city != city or dto.country != country:
                log.warning(
                    "[%s] mismatch city/country across providers: (%s,%s) vs (%s,%s)",
                    request_id, city, country, dto.city, dto.country
                )
            if dto.local_date != local_date:
                log.warning(
                    "[%s] mismatch local_date across providers: %s vs %s",
                    request_id, local_date, dto.local_date
                )

        # 4) Aggregierte Zeitachse (sauber, garantiert 00..23)
        time_axis = [f"{local_date}T{h:02d}:00" for h in range(24)]

        # 5) Pro Stunde aggregieren (Mittelwert über verfügbare Provider)
        temperature = self._avg_per_hour([d.temperature for d in valid])
        humidity = self._avg_per_hour([d.humidity for d in valid])
        precipitation = self._avg_per_hour([d.precipitation for d in valid])

        sources = [d.source for d in valid]
        partial = (len(valid) < 3)  # sobald mindestens einer fehlt/ungültig ist

        result = AggregatedDTO(
            city=city,
            country=country,
            local_date=local_date,
            time=time_axis,
            temperature=temperature,
            humidity=humidity,
            precipitation=precipitation,
            sources=sources,
            partial=partial,
        )

        callback.on_aggregated_result(
            request_id=request_id,
            result=result,
            error=None,
        )

    # -------------------------
    # Helpers
    # -------------------------

    @staticmethod
    def _times_are_0_to_23(times: List[str]) -> bool:
        """
        Erwartet 24 Strings, die Stunden 00..23 abdecken.
        Akzeptiert z.B. "2025-12-29T00:00" oder "2025-12-29T00:00:00" usw.
        """
        if not isinstance(times, list) or len(times) != 24:
            return False

        hours: List[int] = []
        for t in times:
            if not isinstance(t, str) or "T" not in t:
                return False
            try:
                # "YYYY-MM-DDTHH:MM" -> HH an Position 11-13
                hh = int(t[11:13])
            except Exception:
                return False
            hours.append(hh)

        return hours == list(range(24))

    @staticmethod
    def _avg_per_hour(series_list: List[List[float]]) -> List[float]:
        """
        series_list: Liste von Arrays (je Provider), jeweils Länge 24.
        Ergebnis: Länge 24, pro Index Mittelwert über alle validen Werte.
        """
        # Normalize auf Länge 24 (zur Sicherheit)
        norm: List[List[float]] = [Aggregator._ensure_len24_float(s) for s in series_list]

        out: List[float] = []
        for i in range(24):
            vals: List[float] = []
            for s in norm:
                v = s[i]
                if isinstance(v, float) and math.isnan(v):
                    continue
                try:
                    vals.append(float(v))
                except Exception:
                    continue

            if not vals:
                out.append(float("nan"))
            else:
                out.append(sum(vals) / len(vals))

        return out

    @staticmethod
    def _ensure_len24_float(arr: List[float]) -> List[float]:
        if not isinstance(arr, list):
            return [float("nan")] * 24
        out: List[float] = []
        for x in arr[:24]:
            try:
                out.append(float(x))
            except Exception:
                out.append(float("nan"))
        if len(out) < 24:
            out.extend([float("nan")] * (24 - len(out)))
        return out