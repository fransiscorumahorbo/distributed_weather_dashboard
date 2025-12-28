from __future__ import annotations

from interfaces import IAggregatorFactory, IAggregator
from impl import Aggregator
from logging_utils import get_logger


class SimpleAggregatorFactory(IAggregatorFactory):
    def create(self) -> IAggregator:
        log = get_logger(__name__, request_id="-")
        log.info("Creating Aggregator instance")
        return Aggregator()