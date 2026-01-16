from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional, Tuple, Any
import logging


@dataclass(frozen=True)
class CacheKey:
    api_id: int              # 1..3
    lat: float
    lon: float


@dataclass
class CacheEntry:
    value: Any               # hier: WeatherDataDTO
    inserted_at_utc: datetime


class ICache(ABC):
    @abstractmethod
    def get(self, key: CacheKey, request_id: str) -> Optional[Any]:
        pass

    @abstractmethod
    def put(self, key: CacheKey, value: Any, request_id: str) -> None:
        pass

    @abstractmethod
    def invalidate(self, key: CacheKey, request_id: str) -> None:
        pass


class InMemoryTTLCache(ICache):
    """
    Einfacher In-Memory TTL Cache pro Pod (Trade-off: bei Scaling nicht geteilt).
    """
    def __init__(self, ttl_seconds: int = 60) -> None:
        self._ttl = timedelta(seconds=ttl_seconds)
        self._store: Dict[CacheKey, CacheEntry] = {}
        self._log = logging.getLogger(self.__class__.__name__)

    def get(self, key: CacheKey, request_id: str) -> Optional[Any]:
        entry = self._store.get(key)
        if not entry:
            self._log.info("[%s] CACHE MISS key=%s", request_id, key)
            return None

        now = datetime.now(timezone.utc)
        age = now - entry.inserted_at_utc
        if age > self._ttl:
            self._log.info("[%s] CACHE STALE age=%ss key=%s", request_id, int(age.total_seconds()), key)
            self._store.pop(key, None)
            return None

        self._log.info("[%s] CACHE HIT age=%ss key=%s", request_id, int(age.total_seconds()), key)
        return entry.value

    def put(self, key: CacheKey, value: Any, request_id: str) -> None:
        self._store[key] = CacheEntry(value=value, inserted_at_utc=datetime.now(timezone.utc))
        self._log.info("[%s] CACHE PUT key=%s", request_id, key)

    def invalidate(self, key: CacheKey, request_id: str) -> None:
        existed = key in self._store
        self._store.pop(key, None)
        self._log.info("[%s] CACHE INVALIDATE existed=%s key=%s", request_id, existed, key)