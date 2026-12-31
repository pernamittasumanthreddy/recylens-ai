"""Tests for e-waste visual screening analyzer."""

import numpy as np

from ml_engine.classification.analyzers.ewaste import analyze_ewaste_stream
from ml_engine.classification.preprocessing import preprocess_image


def test_ewaste_detects_pcb_and_includes_safety_warning():
    pcb = np.full((128, 128, 3), [22, 88, 52], dtype=np.uint8)
    res = analyze_ewaste_stream(preprocess_image(pcb))
    assert res["advisory_subtype"] == "circuit_board"
    assert "batteries" in res["safety_warning"].lower()
