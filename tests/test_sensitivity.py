"""Tests for what-if quality uplift sensitivity scenarios."""

from ml_engine.regression.sensitivity import compute_quality_uplift_scenarios


def test_scenarios_return_baseline_cleaned_and_premium():
    rows = compute_quality_uplift_scenarios(
        category="metals",
        subtype="copper",
        net_weight_kg=100.0,
        current_quality_score=60.0,
        current_contamination_pct=20.0,
        admin_rate_per_kg=7.50,
        processing_cost_per_kg=0.16,
    )
    assert len(rows) == 3
    assert rows[0]["uplift_vs_baseline"] == 0.0
    assert rows[2]["estimated_net_value"] >= rows[0]["estimated_net_value"]
