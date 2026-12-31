"""Tests for OpenCV visual quality surface indicator extraction."""

import numpy as np

from ml_engine.classification.preprocessing import preprocess_image
from ml_engine.quality.feature_extraction import extract_quality_visual_features


def test_visual_features_bounded_and_tagged():
    uniform = np.full((128, 128, 3), 210, dtype=np.uint8)
    noisy = np.random.default_rng(3).integers(0, 255, (128, 128, 3), dtype=np.uint8)
    f_clean = extract_quality_visual_features(preprocess_image(uniform))
    f_noisy = extract_quality_visual_features(preprocess_image(noisy))

    for f in (f_clean, f_noisy):
        assert f["is_visual_estimate_only"] is True
        assert 0.0 <= f["dirt_indicator"] <= 100.0
        assert 0.0 <= f["mixture_indicator"] <= 100.0
        assert 0.0 <= f["damage_indicator"] <= 100.0
        assert 0.0 <= f["moisture_proxy"] <= 100.0

    assert f_noisy["damage_indicator"] > f_clean["damage_indicator"]
