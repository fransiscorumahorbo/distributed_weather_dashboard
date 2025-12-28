from __future__ import annotations

import logging
from typing import Optional


class RequestIdAdapter(logging.LoggerAdapter):
    """Sorgt dafür, dass request_id automatisch in jeder Logzeile auftaucht."""
    def process(self, msg, kwargs):
        return f"[request_id={self.extra.get('request_id', '-')}] {msg}", kwargs


def get_logger(name: str, request_id: Optional[str] = None) -> RequestIdAdapter:
    base = logging.getLogger(name)
    return RequestIdAdapter(base, {"request_id": request_id or "-"})


def configure_logging(level: int = logging.INFO) -> None:
    """
    Einmal pro Prozess aufrufen.
    """
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )