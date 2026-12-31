"""Tests for valuation ledger arithmetic integrity verifier."""

from apps.valuation.verifier import verify_valuation_arithmetic


def test_verifier_passes_valid_and_flags_mismatch():
    ok = verify_valuation_arithmetic(
        recoverable_weight_kg=80.0,
        quality_adjusted_rate_per_kg=1.50,
        gross_material_value=120.0,
        processing_cost=12.0,
        formula_net_value=108.0,
    )
    assert ok["valid"] is True

    bad = verify_valuation_arithmetic(
        recoverable_weight_kg=80.0,
        quality_adjusted_rate_per_kg=1.50,
        gross_material_value=200.0,
        processing_cost=12.0,
        formula_net_value=108.0,
    )
    assert bad["valid"] is False
