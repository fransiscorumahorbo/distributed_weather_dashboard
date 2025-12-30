from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional, List

import pytest

from src.application.aggregator.aggregator import Aggregator
from src.contracts.dto import WeatherDataDTO
from src.contracts.dto import AggregatedDTO
from src.contracts.interfaces import IAggregatorCallback


# -----------------------------
# Test Callback
# -----------------------------

@dataclass
class CaptureCallback(IAggregatorCallback):
    called: int = 0
    last_request_id: Optional[str] = None
    last_result: Optional[AggregatedDTO] = None
    last_error: Optional[str] = None

    def on_aggregated_result(
        self,
        *,
        request_id: str,
        result: Optional[AggregatedDTO],
        error: Optional[str] = None,
    ) -> None:
        self.called += 1
        self.last_request_id = request_id
        self.last_result = result
        self.last_error = error


# -----------------------------
# Helpers
# -----------------------------

def hours_0_to_23(local_date: str) -> List[str]:
    return [f"{local_date}T{h:02d}:00" for h in range(24)]


def make_dto(
    *,
    city: str = "Hamburg",
    country: str = "DE",
    source: str = "S1",
    local_date: str = "2025-12-29",
    time: Optional[List[str]] = None,
    temperature: Optional[List[float]] = None,
    humidity: Optional[List[float]] = None,
    precipitation: Optional[List[float]] = None,
) -> WeatherDataDTO:
    t = time if time is not None else hours_0_to_23(local_date)
    temp = temperature if temperature is not None else [10.0] * 24
    hum = humidity if humidity is not None else [50.0] * 24
    prec = precipitation if precipitation is not None else [0.0] * 24

    return WeatherDataDTO(
        city=city,
        country=country,
        source=source,
        time=t,
        temperature=temp,
        humidity=hum,
        precipitation=prec,
        local_date=local_date,
    )


# -----------------------------
# Tests
# -----------------------------

def test_all_none_returns_unreachable():
    aggr = Aggregator()
    cb = CaptureCallback()

    aggr.aggregate(
        request_id="r1",
        dto1=None,
        dto2=None,
        dto3=None,
        callback=cb,
    )

    assert cb.called == 1
    assert cb.last_request_id == "r1"
    assert cb.last_result is None
    assert cb.last_error == "unreachable"


def test_one_valid_dto_produces_partial_true_and_time_axis_from_local_date():
    aggr = Aggregator()
    cb = CaptureCallback()

    dto = make_dto(source="Open-Meteo", local_date="2025-12-29")

    aggr.aggregate(
        request_id="r2",
        dto1=dto,
        dto2=None,
        dto3=None,
        callback=cb,
    )

    assert cb.called == 1
    assert cb.last_error is None
    assert cb.last_result is not None

    res = cb.last_result
    assert res.city == "Hamburg"
    assert res.country == "DE"
    assert res.local_date == "2025-12-29"
    assert res.partial is True
    assert res.sources == ["Open-Meteo"]

    # time axis wird vom Aggregator neu gebaut (00..23)
    assert res.time == hours_0_to_23("2025-12-29")
    assert len(res.temperature) == 24
    assert len(res.humidity) == 24
    assert len(res.precipitation) == 24

    # bei nur einem Provider entspricht der Mittelwert genau dessen Wert
    assert res.temperature[0] == 10.0
    assert res.humidity[0] == 50.0
    assert res.precipitation[0] == 0.0


def test_three_valid_dtos_produces_partial_false_and_sources_all():
    aggr = Aggregator()
    cb = CaptureCallback()

    d1 = make_dto(source="S1", temperature=[0.0] * 24)
    d2 = make_dto(source="S2", temperature=[10.0] * 24)
    d3 = make_dto(source="S3", temperature=[20.0] * 24)

    aggr.aggregate(
        request_id="r3",
        dto1=d1,
        dto2=d2,
        dto3=d3,
        callback=cb,
    )

    assert cb.called == 1
    assert cb.last_error is None
    assert cb.last_result is not None

    res = cb.last_result
    assert res.partial is False
    assert res.sources == ["S1", "S2", "S3"]
    # Mittelwert (0 + 10 + 20)/3 = 10
    assert res.temperature[5] == pytest.approx(10.0)


def test_nan_values_are_ignored_in_average():
    aggr = Aggregator()
    cb = CaptureCallback()

    # Provider A: 10 überall
    d1 = make_dto(source="A", temperature=[10.0] * 24)
    # Provider B: NaN an Index 0, sonst 30
    temp_b = [30.0] * 24
    temp_b[0] = float("nan")
    d2 = make_dto(source="B", temperature=temp_b)

    aggr.aggregate(
        request_id="r4",
        dto1=d1,
        dto2=d2,
        dto3=None,
        callback=cb,
    )

    res = cb.last_result
    assert res is not None
    assert res.partial is True
    assert res.sources == ["A", "B"]

    # index 0: nur A zählt (B ist NaN) -> 10
    assert res.temperature[0] == pytest.approx(10.0)

    # index 1: (10 + 30) / 2 = 20
    assert res.temperature[1] == pytest.approx(20.0)


def test_padding_short_series_to_24():
    aggr = Aggregator()
    cb = CaptureCallback()

    # Temperatur-Liste zu kurz (1 Element) -> wird auf 24 gepadded mit NaN
    d1 = make_dto(source="A", temperature=[5.0])
    d2 = make_dto(source="B", temperature=[15.0] * 24)

    aggr.aggregate(
        request_id="r5",
        dto1=d1,
        dto2=d2,
        dto3=None,
        callback=cb,
    )

    res = cb.last_result
    assert res is not None
    assert len(res.temperature) == 24

    # index 0: avg(5,15)=10
    assert res.temperature[0] == pytest.approx(10.0)

    # index 1: d1 ist NaN (gepadded) -> nur d2 zählt => 15
    assert res.temperature[1] == pytest.approx(15.0)


def test_invalid_times_treated_as_missing_partial():
    aggr = Aggregator()
    cb = CaptureCallback()

    invalid_time = ["2025-12-29T00:00"] * 24  # 24x "00" => nicht 0..23
    bad = make_dto(source="BAD", time=invalid_time)
    good = make_dto(source="GOOD", temperature=[7.0] * 24)

    aggr.aggregate(
        request_id="r6",
        dto1=bad,     # wird verworfen
        dto2=good,
        dto3=None,
        callback=cb,
    )

    res = cb.last_result
    assert res is not None
    assert res.partial is True
    assert res.sources == ["GOOD"]
    assert res.temperature[3] == pytest.approx(7.0)


def test_all_invalid_times_returns_unreachable():
    aggr = Aggregator()
    cb = CaptureCallback()

    invalid_time = ["2025-12-29T00:00"] * 24
    d1 = make_dto(source="X", time=invalid_time)
    d2 = make_dto(source="Y", time=invalid_time)
    d3 = make_dto(source="Z", time=invalid_time)

    aggr.aggregate(
        request_id="r7",
        dto1=d1,
        dto2=d2,
        dto3=d3,
        callback=cb,
    )

    assert cb.called == 1
    assert cb.last_result is None
    assert cb.last_error == "unreachable"


if __name__ == "__main__":
    import pytest as _pytest
    raise SystemExit(_pytest.main(["-q", __file__]))