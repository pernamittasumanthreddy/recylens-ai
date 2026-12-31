"""Tests for RecycLens reference code identifier."""

from apps.core.references import identify_reference_type


def test_identifies_all_reference_types():
    assert identify_reference_type("RCL-20261231-AB12CD") == "assessment"
    assert identify_reference_type("BCH-20261231-A1B2") == "batch"
    assert identify_reference_type("TX-20261231-FF00") == "transaction"
    assert identify_reference_type("INVALID-123") is None
