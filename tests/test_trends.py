"""Tests for analytics moving average and percent growth helpers."""

from apps.analytics.trends import moving_average, percent_growth


def test_moving_average_and_growth():
    assert moving_average([]) == []
    assert moving_average([10.0, 20.0, 30.0, 40.0], window=2) == [10.0, 15.0, 25.0, 35.0]
    assert percent_growth(100.0, 125.0) == 25.0
    assert percent_growth(0.0, 50.0) == 100.0
    assert percent_growth(0.0, 0.0) == 0.0
