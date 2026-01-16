from __future__ import annotations

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

log = logging.getLogger("TimezoneService")


class TimezoneService:
    """
    Versucht, den Namen der Zeitzone anhand von lat/lon mithilfe von timezonefinder zu ermitteln, falls dieses installiert ist.
    Falls nicht, wird UTC verwendet.
    """

    def __init__(self) -> None:
        self._tf = None
        try:
            from timezonefinder import TimezoneFinder  # type: ignore
            self._tf = TimezoneFinder()
            log.info("timezonefinder available")
        except Exception:
            self._tf = None
            log.info("timezonefinder NOT installed -> falling back to UTC")

    def timezone_from_latlon(self, lat: float, lon: float) -> str:
        if self._tf is None:
            return "UTC"
        try:
            tz = self._tf.timezone_at(lat=lat, lng=lon)
            return tz or "UTC"
        except Exception:
            return "UTC"

    def local_date_iso(self, tz_name: str) -> str:
        try:
            now_local = datetime.now(ZoneInfo(tz_name))
            return now_local.date().isoformat()
        except Exception:
            now_utc = datetime.now(ZoneInfo("UTC"))
            return now_utc.date().isoformat()