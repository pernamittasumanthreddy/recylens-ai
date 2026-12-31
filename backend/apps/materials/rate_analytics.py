"""Local material rate change analytics and sanity-check guards."""

from __future__ import annotations


def compute_rate_change_pct(previous: float | None, new_rate: float) -> float | None:
    if previous is None or previous <= 0:
        return None
    return round(((float(new_rate) - float(previous)) / float(previous)) * 100.0, 2)


def is_anomalous_rate_change(previous: float | None, new_rate: float, threshold_pct: float = 50.0) -> bool:
    delta = compute_rate_change_pct(previous, new_rate)
    if delta is None:
        return False
    return abs(delta) >= threshold_pct
