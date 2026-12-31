"""Tests for plastic visual screening analyzer."""

import numpy as np

from ml_engine.classification.analyzers.plastic import analyze_plastic_stream
from ml_engine.classification.preprocessing import preprocess_image


def test_plastic_analyzer_clear_vs_dark():
    clear = analyze_plastic_stream(preprocess_image(np.full((128, 128, 3), 230, dtype=np.uint8)))
    assert clear["requires_physical_resin_check"] is True
    assert clear["category"] == "plastic"
    dark = analyze_plastic_stream(preprocess_image(np.full((128, 128, 3), 25, dtype=np.uint8)))
    assert dark["advisory_subtype"] in ("mixed_plastic", "pp", "pet", "hdpe")
