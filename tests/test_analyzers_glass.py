"""Tests for glass cullet color-sorting analyzer."""

import numpy as np

from ml_engine.classification.analyzers.glass import analyze_glass_stream
from ml_engine.classification.preprocessing import preprocess_image


def test_glass_analyzer_detects_tints():
    green_img = np.full((128, 128, 3), [55, 145, 85], dtype=np.uint8)
    assert analyze_glass_stream(preprocess_image(green_img))["advisory_subtype"] == "green_glass"
    amber_img = np.full((128, 128, 3), [175, 105, 35], dtype=np.uint8)
    assert analyze_glass_stream(preprocess_image(amber_img))["advisory_subtype"] == "brown_glass"
