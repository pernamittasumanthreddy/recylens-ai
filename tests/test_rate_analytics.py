"""Tests for local material rate change analytics."""

from apps.materials.rate_analytics import compute_rate_change_pct, is_anomalous_rate_change


def test_rate_change_and_anomaly_guard():
    assert compute_rate_change_pct(None, 2.0) is None
    assert compute_rate_change_pct(1.0, 1.25) == 25.0
    assert is_anomalous_rate_change(1.0, 1.25) is False
    assert is_anomalous_rate_change(1.0, 10.0) is True
