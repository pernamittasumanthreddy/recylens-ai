"""Unit tests for RecycLens password complexity validator."""

import pytest
from django.core.exceptions import ValidationError

from apps.accounts.validators import RecycLensPasswordComplexityValidator


@pytest.mark.parametrize(
    "weak",
    [
        "short1!",
        "alllowercase123!",
        "ALLUPPERCASE123!",
        "NoDigitsSymbol!",
        "NoSymbols1234",
    ],
)
def test_rejects_weak_passwords(weak):
    validator = RecycLensPasswordComplexityValidator()
    with pytest.raises(ValidationError):
        validator.validate(weak)


def test_accepts_strong_password():
    validator = RecycLensPasswordComplexityValidator()
    validator.validate("RecycLens@2026!")
    assert "uppercase" in validator.get_help_text().lower()
