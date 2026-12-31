"""Shared domain validation helpers for RecycLens AI serializers."""

from __future__ import annotations

import re

SUPPORTED_CURRENCIES = {"USD", "EUR", "GBP", "INR", "CAD", "AUD"}


def validate_percentage(value: float, field_name: str = "value") -> float:
    num = float(value)
    if num < 0.0 or num > 100.0:
        raise ValueError(f"{field_name} must be between 0 and 100.")
    return round(num, 2)


def validate_currency_code(code: str) -> str:
    norm = (code or "").strip().upper()
    if norm not in SUPPORTED_CURRENCIES:
        raise ValueError(f"Unsupported currency '{code}'. Allowed: {', '.join(sorted(SUPPORTED_CURRENCIES))}")
    return norm


def validate_facility_code(code: str) -> str:
    norm = (code or "").strip().upper()
    if not re.match(r"^[A-Z0-9\-]{3,40}$", norm):
        raise ValueError("Facility code must be 3-40 uppercase letters, digits, or hyphens.")
    return norm
