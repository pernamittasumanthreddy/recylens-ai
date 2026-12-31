"""Tests for illustrative sustainability impact calculators."""

from apps.analytics.sustainability import estimate_environmental_impact


def test_co2e_and_energy_calculations():
    res = estimate_environmental_impact("metals", 100.0)
    assert res["estimated_co2e_saved_kg"] == 640.0
    assert res["estimated_energy_saved_kwh"] == 1400.0
    assert res["is_illustrative_estimate"] is True
