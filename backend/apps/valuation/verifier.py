"""Arithmetic integrity verifier for ValuationPrediction ledger records."""

from __future__ import annotations


def verify_valuation_arithmetic(
    *,
    recoverable_weight_kg: float,
    quality_adjusted_rate_per_kg: float,
    gross_material_value: float,
    processing_cost: float,
    formula_net_value: float,
    tolerance: float = 0.05,
) -> dict:
    expected_gross = round(float(recoverable_weight_kg) * float(quality_adjusted_rate_per_kg), 2)
    expected_net = round(max(0.0, expected_gross - float(processing_cost)), 2)
    gross_ok = abs(expected_gross - float(gross_material_value)) <= tolerance
    net_ok = abs(expected_net - float(formula_net_value)) <= tolerance
    return {
        "valid": gross_ok and net_ok,
        "expected_gross": expected_gross,
        "expected_net": expected_net,
        "gross_diff": round(expected_gross - float(gross_material_value), 4),
        "net_diff": round(expected_net - float(formula_net_value), 4),
    }
