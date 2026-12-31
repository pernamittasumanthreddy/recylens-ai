"""Tests covering all branches of the recovery recommendation engine."""

from apps.recommendations.services import generate_recovery_recommendation


def test_battery_triggers_safe_handling():
    r = generate_recovery_recommendation(
        category="other_recyclables", subtype="batteries", quality_score=85, quality_grade="premium", contamination_pct=2, recoverable_pct=88
    )
    assert r["method"] == "safe_handling"
    assert r["priority"] == "caution"
    assert "short-circuit" in r["safety_notes"].lower()


def test_rejected_grade_returns_rejection():
    r = generate_recovery_recommendation(
        category="plastic", subtype="mixed_plastic", quality_score=18, quality_grade="rejected", contamination_pct=78, recoverable_pct=12
    )
    assert r["method"] == "rejection"
    assert r["estimated_material_loss_pct"] == 88.0


def test_ewaste_refurbishment_vs_specialized():
    refurb = generate_recovery_recommendation(
        category="electronic_waste", subtype="computer_parts", quality_score=88, quality_grade="premium", contamination_pct=3, recoverable_pct=90, reusable_condition=True
    )
    assert refurb["method"] == "refurbishment"
    spec = generate_recovery_recommendation(
        category="electronic_waste", subtype="circuit_board", quality_score=74, quality_grade="good", contamination_pct=8, recoverable_pct=80, reusable_condition=False
    )
    assert spec["method"] == "specialized_recycling"


def test_mixed_and_wet_paper_rules():
    mixed = generate_recovery_recommendation(
        category="plastic", subtype="mixed_plastic", quality_score=65, quality_grade="average", contamination_pct=12, recoverable_pct=70, mixed_materials=True
    )
    assert mixed["method"] == "material_separation"

    wet = generate_recovery_recommendation(
        category="paper", subtype="cardboard", quality_score=68, quality_grade="average", contamination_pct=10, recoverable_pct=66, moisture_level=45.0
    )
    assert wet["method"] == "cleaning_and_sorting"
