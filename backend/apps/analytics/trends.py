"""Time-series smoothing and growth-rate utilities for analytics."""

from __future__ import annotations


def moving_average(values: list[float], window: int = 3) -> list[float]:
    if not values or window <= 0:
        return []
    out: list[float] = []
    for i in range(len(values)):
        start = max(0, i - window + 1)
        chunk = values[start : i + 1]
        out.append(round(sum(chunk) / len(chunk), 2))
    return out


def percent_growth(previous: float, current: float) -> float:
    if previous == 0:
        return 100.0 if current > 0 else 0.0
    return round(((current - previous) / abs(previous)) * 100.0, 2)
