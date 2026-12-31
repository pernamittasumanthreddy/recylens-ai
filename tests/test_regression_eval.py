"""Tests for regression evaluation metrics (MAE, MSE, RMSE, R2, CV)."""

import numpy as np
import pytest
from sklearn.linear_model import LinearRegression

from ml_engine.regression.evaluation import compute_cross_validation_scores, evaluate_regression_predictions


def test_exact_regression_metrics():
    y_true = np.array([10.0, 20.0, 30.0, 40.0])
    perfect = evaluate_regression_predictions(y_true, y_true)
    assert perfect["mae"] == 0.0
    assert perfect["rmse"] == 0.0
    assert perfect["r2_score"] == 1.0

    offset = evaluate_regression_predictions(y_true, y_true + 2.0)
    assert offset["mae"] == pytest.approx(2.0)
    assert offset["mse"] == pytest.approx(4.0)
    assert offset["rmse"] == pytest.approx(2.0)


def test_cross_validation_returns_expected_keys():
    x = np.arange(40).reshape(-1, 1).astype(float)
    y = 3.0 * x.ravel() + 5.0
    cv = compute_cross_validation_scores(LinearRegression(), x, y, cv_folds=4, seed=42)
    assert cv["cv_folds"] == 4
    assert cv["cv_r2_mean"] > 0.999
    assert cv["cv_mae_mean"] < 1e-6
