"""Tests for bidirectional weight unit conversion and net weight computation."""

import pytest

from apps.valuation.units import compute_net_weight, from_kilograms, to_kilograms


def test_round_trip_conversions():
    assert to_kilograms(2500, "g") == 2.5
    assert from_kilograms(2.5, "g") == 2500.0
    assert to_kilograms(1.2, "t") == 1200.0
    assert from_kilograms(1200.0, "t") == 1.2


def test_net_weight_validation():
    assert compute_net_weight(50.0, 2.5) == 47.5
    with pytest.raises(ValueError):
        compute_net_weight(10.0, 10.0)
    with pytest.raises(ValueError):
        compute_net_weight(10.0, -1.0)
