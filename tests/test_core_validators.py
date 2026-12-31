"""Tests for shared core domain validators."""

import pytest

from apps.core.validators import validate_currency_code, validate_facility_code, validate_percentage


def test_core_validators():
    assert validate_percentage(55.5) == 55.5
    with pytest.raises(ValueError):
        validate_percentage(105.0)
    assert validate_currency_code("usd") == "USD"
    with pytest.raises(ValueError):
        validate_currency_code("BTC")
    assert validate_facility_code("fac-01") == "FAC-01"
    with pytest.raises(ValueError):
        validate_facility_code("bad code!")
