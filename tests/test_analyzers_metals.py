"""Tests for metal optical screening analyzer."""

import numpy as np

from ml_engine.classification.analyzers.metals import analyze_metal_stream
from ml_engine.classification.preprocessing import preprocess_image


def test_metal_analyzer_returns_copper_and_aluminium_hints():
    copper_rgb = np.full((128, 128, 3), [210, 105, 45], dtype=np.uint8)
    res_cu = analyze_metal_stream(preprocess_image(copper_rgb))
    assert res_cu["advisory_subtype"] in ("copper", "brass")
    assert "magnet" in res_cu["recommended_verification"].lower()

    alu_rgb = np.full((128, 128, 3), [200, 202, 205], dtype=np.uint8)
    res_al = analyze_metal_stream(preprocess_image(alu_rgb))
    assert res_al["advisory_subtype"] in ("aluminium", "steel")
