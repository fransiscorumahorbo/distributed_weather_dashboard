from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from interfaces import (
    WeatherDataDTO,
    AggregatedDTO,
    IAggregator,
    IAggregationCallback,
)

from logging_utils import get_logger


class Aggregator(IAggregator):
    """
    Ein einfacher Aggregator:
    - nimmt pro Stunde den Mittelwert über alle eingegangenen Quellen
    - setzt partial=True, wenn mindestens ein Teilresultat partial war
      oder wenn weniger als erwartete Quellen angekommen sind (falls ihr das später prüfen wollt)
    """

    def aggregate(
        self,
        request_id: str,
        weather_parts: List[Optional[WeatherDataDTO]],
        callback: IAggregationCallback,
    ) -> AggregatedDTO:
        log = get_logger(__name__, request_id)

        log.info("Aggregation started")
        log.debug("Received %d parts (including None)", len(weather_parts))

        # Provider-Ausfälle zählen
        none_count = sum(1 for p in weather_parts if p is None)
        log.info("Missing provider results: %d", none_count)

        # gültige Ergebnisse
        valid_parts = [p for p in weather_parts if p is not None]
        log.info("Valid provider results: %d", len(valid_parts))

        if not valid_parts:
            log.error("No provider data available -> cannot aggregate")
            raise ValueError("No weather data available for aggregation")

        base = valid_parts[0]
        city = base.city
        country = base.country
        time = base.time

        log.info("Aggregating for city=%s, country=%s", city, country)

        # Plausibilitätschecks
        for p in valid_parts:
            if p.city != city or p.country != country:
                log.warning(
                    "Inconsistent metadata detected: (%s,%s) vs (%s,%s) from source=%s",
                    city, country, p.city, p.country, p.source
                )
            if p.time != time:
                log.warning("Time axis mismatch for source=%s", p.source)

        partial = none_count > 0
        sources = [p.source for p in valid_parts]

        log.info("Sources used for aggregation: %s", sources)
        log.info("partial=%s", partial)

        def mean_series(series_list: List[List[float]], metric_name: str) -> List[float]:
            log.debug("Computing mean series for metric=%s", metric_name)

            length = len(series_list[0])
            for idx, s in enumerate(series_list):
                if len(s) != length:
                    log.error(
                        "Series length mismatch in metric=%s at index=%d (expected=%d got=%d)",
                        metric_name, idx, length, len(s),
                    )
                    raise ValueError("Series length mismatch")

            out: List[float] = []
            for i in range(length):
                vals = [s[i] for s in series_list]
                out.append(sum(vals) / len(vals))

            log.debug("Mean series computed for metric=%s length=%d", metric_name, len(out))
            return out

        log.info("Computing aggregated metrics")
        temperature = mean_series([p.temperature for p in valid_parts], "temperature")
        humidity = mean_series([p.humidity for p in valid_parts], "humidity")
        precipitation = mean_series([p.precipitation for p in valid_parts], "precipitation")

        aggregated = AggregatedDTO(
            city=city,
            country=country,
            timestamp=datetime.utcnow().replace(microsecond=0).isoformat(),
            time=time,
            temperature=temperature,
            humidity=humidity,
            precipitation=precipitation,
            sources=sources,
            partial=partial,
        )

        log.info("Aggregation finished, invoking callback")
        try:
            callback.on_aggregated(request_id, aggregated)
            log.info("Callback invoked successfully")
        except Exception:
            # Callback-Fehler
            log.exception("Callback invocation failed")
            raise

        log.info("Aggregation completed successfully")
        return aggregated