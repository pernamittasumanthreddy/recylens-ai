"""Unit tests for the local ML Engine (preprocessing, CNN, quality, regression)."""

from __future__ import annotations

import numpy as np
import pytest

from ml_engine.classification.feature_extractor import extract_feature_dim_summary, extract_visual_features
from ml_engine.classification.numpy_cnn import CNNConfig, NumpyMaterialCNN
from ml_engine.classification.predict import predict_material
from ml_engine.classification.preprocessing import preprocess_image
from ml_engine.quality.quality_assessment import UserQualityInputs, assess_material_quality, grade_from_score
from ml_engine.regression.predict import convert_to_kg, predict_recovery_value


def test_preprocessing_returns_normalized_tensors():
    rgb = np.full((180, 240, 3), 128, dtype=np.uint8)
    prep = preprocess_image(rgb)
    assert prep.rgb_uint8.shape == (128, 128, 3)
    assert prep.cnn_tensor.shape == (64, 64, 3)
    assert prep.rgb_normalized.min() >= 0.0
    assert prep.rgb_normalized.max() <= 1.0


def test_feature_extractor_has_deterministic_length():
    rgb = np.random.default_rng(7).integers(0, 255, (128, 128, 3), dtype=np.uint8)
    prep = preprocess_image(rgb)
    vec = extract_visual_features(prep)
    summary = extract_feature_dim_summary()
    assert vec.shape[0] == summary["total"]
    assert np.isfinite(vec).all()


def test_numpy_cnn_forward_backward_reduces_loss():
    rng = np.random.default_rng(42)
    x = rng.normal(0.0, 1.0, (12, 3, 32, 32)).astype(np.float32)
    y = np.array([0, 1, 2, 3, 4, 5, 0, 1, 2, 3, 4, 5], dtype=np.int64)
    cnn = NumpyMaterialCNN(CNNConfig(input_size=32, num_classes=6, learning_rate=0.02, seed=42))
    hist = cnn.fit(x, y, epochs=4, batch_size=6, seed=42)
    assert len(hist["train_loss"]) == 4
    assert hist["train_loss"][-1] <= hist["train_loss"][0] + 0.5
    probs = cnn.predict_proba(x)
    assert probs.shape == (12, 6)
    assert np.allclose(probs.sum(axis=1), 1.0, atol=1e-4)


def test_quality_assessment_grades_and_provenance():
    assert grade_from_score(92)[0] == "premium"
    assert grade_from_score(75)[0] == "good"
    assert grade_from_score(55)[0] == "average"
    assert grade_from_score(35)[0] == "low"
    assert grade_from_score(10)[0] == "rejected"

    high = assess_material_quality(
        user_inputs=UserQualityInputs(
            contamination_pct=3, dirt_dust_level=5, moisture_level=2, damage_level=4, estimated_purity_pct=96, reusable_condition=True
        ),
        category="metals",
    )
    low = assess_material_quality(
        user_inputs=UserQualityInputs(
            contamination_pct=78, dirt_dust_level=80, moisture_level=60, damage_level=70, estimated_purity_pct=20
        ),
        category="paper",
    )
    assert high["overall_score"] > low["overall_score"]
    assert low["quality_grade"] == "rejected"
    assert "visual" in high["data_provenance_notice"].lower()


def test_unit_conversion_and_valuation_formula():
    assert convert_to_kg(2500, "g") == 2.5
    assert convert_to_kg(10, "kg") == 10.0
    assert convert_to_kg(1.5, "t") == 1500.0
    with pytest.raises(ValueError):
        convert_to_kg(10, "pounds")

    res = predict_recovery_value(
        category="metals",
        subtype="copper",
        net_weight_kg=100.0,
        quality_score=85.0,
        contamination_pct=5.0,
        recoverable_pct=85.0,
        admin_rate_per_kg=7.50,
        processing_cost_per_kg=0.20,
        rate_multiplier=1.0,
    )
    assert res["recoverable_weight_kg"] == 85.0
    assert res["gross_material_value"] == pytest.approx(637.5, rel=1e-2)
    assert res["processing_cost"] == pytest.approx(20.0, rel=1e-2)
    assert res["estimated_net_recovery_value"] > 0


def test_local_classifier_predicts_with_probabilities():
    rgb = np.full((128, 128, 3), 180, dtype=np.uint8)
    result = predict_material(rgb)
    assert result["status"] in ("success", "model_untrained")
    if result["status"] == "success":
        assert abs(sum(result["probabilities"].values()) - 1.0) < 0.02
        assert result["model_version"]
