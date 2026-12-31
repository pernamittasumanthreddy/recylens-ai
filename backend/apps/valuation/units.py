"""Bidirectional weight conversion and packaging deduction validators."""

from __future__ import annotations

FACTORS_TO_KG = {
    "g": 0.001,
    "kg": 1.0,
    "t": 1000.0,
    "tonne": 1000.0,
    "tonnes": 1000.0,
    "metric_tonne": 1000.0,
}


def to_kilograms(value: float, unit: str) -> float:
    key = (unit or "").strip().lower()
    if key not in FACTORS_TO_KG:
        raise ValueError(f"Unsupported weight unit: {unit}")
    if value <= 0:
        raise ValueError("Weight must be greater than zero.")
    return round(float(value) * FACTORS_TO_KG[key], 4)


def from_kilograms(kg: float, target_unit: str) -> float:
    key = (target_unit or "").strip().lower()
    if key not in FACTORS_TO_KG:
        raise ValueError(f"Unsupported weight unit: {target_unit}")
    return round(float(kg) / FACTORS_TO_KG[key], 4)


def compute_net_weight(gross_kg: float, packaging_kg: float = 0.0) -> float:
    if gross_kg <= 0:
        raise ValueError("Gross weight must be positive.")
    if packaging_kg < 0:
        raise ValueError("Packaging weight cannot be negative.")
    if packaging_kg >= gross_kg:
        raise ValueError("Packaging weight must be strictly less than gross weight.")
    return round(float(gross_kg) - float(packaging_kg), 4)
