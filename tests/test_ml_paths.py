"""Tests for ML engine canonical path resolution."""

import pytest

from ml_engine.utils.paths import ML_ENGINE_DIR, resolve_ml_dir


def test_resolve_ml_dir_stays_inside_ml_engine():
    target = resolve_ml_dir("classification")
    assert target == ML_ENGINE_DIR / "classification"
    with pytest.raises(ValueError):
        resolve_ml_dir("../../etc")
