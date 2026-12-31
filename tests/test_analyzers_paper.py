"""Tests for paper optical grade screening helper."""

import numpy as np

from ml_engine.classification.analyzers.paper import analyze_paper_stream
from ml_engine.classification.preprocessing import preprocess_image


def test_paper_analyzer_kraft_and_white():
    kraft = np.full((128, 128, 3), [182, 142, 96], dtype=np.uint8)
    assert analyze_paper_stream(preprocess_image(kraft))["advisory_subtype"] in ("cardboard", "mixed_paper")
    white = np.full((128, 128, 3), [245, 244, 240], dtype=np.uint8)
    assert "moisture" in analyze_paper_stream(preprocess_image(white))["moisture_disclaimer"].lower()
