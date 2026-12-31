"""Regression model evaluation (MAE, MSE, RMSE, R2, Cross-Validation)."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_score


def evaluate_regression_predictions(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
    mae = float(mean_absolute_error(y_true, y_pred))
    mse = float(mean_squared_error(y_true, y_pred))
    rmse = float(np.sqrt(mse))
    r2 = float(r2_score(y_true, y_pred))
    return {
        "mae": round(mae, 4),
        "mse": round(mse, 4),
        "rmse": round(rmse, 4),
        "r2_score": round(r2, 4),
    }


def compute_cross_validation_scores(
    estimator: Any, x: Any, y: np.ndarray, cv_folds: int = 5, seed: int = 42
) -> dict[str, float]:
    kf = KFold(n_splits=cv_folds, shuffle=True, random_state=seed)
    r2_scores = cross_val_score(estimator, x, y, cv=kf, scoring="r2", n_jobs=1)
    neg_mae_scores = cross_val_score(estimator, x, y, cv=kf, scoring="neg_mean_absolute_error", n_jobs=1)
    return {
        "cv_r2_mean": round(float(np.mean(r2_scores)), 4),
        "cv_r2_std": round(float(np.std(r2_scores)), 4),
        "cv_mae_mean": round(float(-np.mean(neg_mae_scores)), 4),
        "cv_mae_std": round(float(np.std(neg_mae_scores)), 4),
        "cv_folds": cv_folds,
    }
