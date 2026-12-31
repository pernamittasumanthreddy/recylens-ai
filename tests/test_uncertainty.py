"""Tests for classification uncertainty metrics."""

from ml_engine.classification.uncertainty import compute_uncertainty_metrics


def test_confident_vs_ambiguous_predictions():
    confident = compute_uncertainty_metrics({"metals": 0.92, "plastic": 0.04, "paper": 0.02, "glass": 0.02})
    assert confident["needs_manual_review"] is False
    assert confident["top2_margin"] > 0.8

    ambiguous = compute_uncertainty_metrics({"metals": 0.30, "plastic": 0.28, "paper": 0.22, "glass": 0.20})
    assert ambiguous["needs_manual_review"] is True
    assert ambiguous["entropy_normalized"] > 0.9
