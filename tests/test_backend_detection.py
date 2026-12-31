"""Tests for local deep-learning backend detection and selection."""

from ml_engine.classification.model import detect_available_dl_backends, select_best_backend


def test_always_selects_valid_local_backend():
    avail = detect_available_dl_backends()
    assert avail["numpy_cnn"] is True
    assert avail["sklearn_ensemble"] is True
    chosen = select_best_backend()
    assert chosen in ("pytorch", "tensorflow", "numpy_cnn_hybrid")
    assert select_best_backend("numpy_cnn") == "numpy_cnn"
