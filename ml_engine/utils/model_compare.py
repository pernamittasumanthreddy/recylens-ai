"""Local ML model version comparison and promotion decision helpers."""

from __future__ import annotations


def compare_classification_models(baseline_metrics: dict, candidate_metrics: dict) -> dict:
    keys = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]
    deltas = {
        k: round(float(candidate_metrics.get(k, 0.0)) - float(baseline_metrics.get(k, 0.0)), 4)
        for k in keys
    }
    promote = deltas["f1_macro"] >= 0.0 and deltas["accuracy"] >= -0.005
    return {"deltas": deltas, "recommend_promotion": promote}


def compare_regression_models(baseline_best: dict, candidate_best: dict) -> dict:
    r2_delta = round(float(candidate_best.get("r2_score", 0.0)) - float(baseline_best.get("r2_score", 0.0)), 4)
    rmse_delta = round(float(candidate_best.get("rmse", 0.0)) - float(baseline_best.get("rmse", 0.0)), 4)
    mae_delta = round(float(candidate_best.get("mae", 0.0)) - float(baseline_best.get("mae", 0.0)), 4)
    promote = r2_delta >= 0.0 and rmse_delta <= 0.0
    return {
        "r2_delta": r2_delta,
        "rmse_delta": rmse_delta,
        "mae_delta": mae_delta,
        "recommend_promotion": promote,
    }
