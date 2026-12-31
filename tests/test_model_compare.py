"""Tests for model version comparison helpers."""

from ml_engine.utils.model_compare import compare_classification_models, compare_regression_models


def test_classification_and_regression_promotion_checks():
    cls_better = compare_classification_models(
        {"accuracy": 0.90, "f1_macro": 0.89},
        {"accuracy": 0.94, "f1_macro": 0.93},
    )
    assert cls_better["recommend_promotion"] is True

    reg_worse = compare_regression_models(
        {"r2_score": 0.99, "rmse": 4.0, "mae": 2.0},
        {"r2_score": 0.95, "rmse": 9.0, "mae": 5.0},
    )
    assert reg_worse["recommend_promotion"] is False
