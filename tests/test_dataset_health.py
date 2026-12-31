"""Tests for dataset class-balance health diagnostics."""

from ml_engine.classification.dataset_health import analyze_class_distribution


def test_balanced_and_imbalanced_datasets():
    bal = analyze_class_distribution({"plastic": 25, "metals": 24, "paper": 26})
    assert bal["balanced"] is True
    assert bal["warnings"] == []

    imb = analyze_class_distribution({"plastic": 50, "metals": 5, "glass": 0})
    assert imb["balanced"] is False
    assert "glass" in imb["empty_classes"]
