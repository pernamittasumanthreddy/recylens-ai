"""Tests for image capture quality readiness scorer."""

import numpy as np

from ml_engine.classification.capture_diagnostics import score_capture_quality
from ml_engine.classification.preprocessing import preprocess_image


def test_dark_uniform_image_triggers_tips():
    dark = np.full((128, 128, 3), 15, dtype=np.uint8)
    diag = score_capture_quality(preprocess_image(dark, normalize_lighting=False))
    assert diag["capture_score"] < 80
    assert len(diag["tips"]) >= 1
