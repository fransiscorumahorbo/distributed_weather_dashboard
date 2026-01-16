from __future__ import annotations

import csv
from pathlib import Path


STATS_CSV = Path(".logs/nfa_weather_stats.csv")

# NFA Ziele
P95_MS_MAX = 2000.0
RPS_MIN = 50.0 / 60.0   # 0.8333...
FAILURES_MAX = 0


def _to_float(s: str) -> float:
    try:
        return float(s.strip())
    except Exception:
        return float("nan")


def main() -> int:
    if not STATS_CSV.exists():
        print(f"Missing {STATS_CSV}. Run locust with --csv first.")
        return 2

    with STATS_CSV.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    # locust schreibt eine "Aggregated" Zeile
    agg = next((r for r in rows if r.get("Name") == "Aggregated"), None)
    if agg is None:
        print("No Aggregated row found in stats csv.")
        return 2

    p95 = _to_float(agg.get("95%", "nan"))          # ms
    rps = _to_float(agg.get("Requests/s", "nan"))  # req/s
    # Failures über alle Zeilen summieren, aber warmup ignorieren
    failures = 0
    for r in rows:
        name = (r.get("Name") or "").lower()
        if name in ("aggregated", "total"):
            continue
        if "warmup" in name:
            continue
        failures += int(float(r.get("Failure Count", "0") or "0"))

    ok = True

    if not (p95 <= P95_MS_MAX):
        ok = False
        print(f"[FAIL] NFA-01 P95 too high: {p95:.1f}ms > {P95_MS_MAX}ms")
    else:
        print(f"[OK]   NFA-01 P95: {p95:.1f}ms <= {P95_MS_MAX}ms")

    if not (rps >= RPS_MIN):
        ok = False
        print(f"[FAIL] NFA-02 Throughput too low: {rps:.3f} req/s < {RPS_MIN:.3f} req/s (50/min)")
    else:
        print(f"[OK]   NFA-02 Throughput: {rps:.3f} req/s >= {RPS_MIN:.3f} req/s (50/min)")

    if failures > FAILURES_MAX:
        ok = False
        print(f"[FAIL] Failures: {failures} > {FAILURES_MAX}")
    else:
        print(f"[OK]   Failures: {failures}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())