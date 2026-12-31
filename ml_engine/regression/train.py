"""Training & comparison pipeline for all recovery value regression algorithms."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from ml_engine.regression.evaluation import compute_cross_validation_scores, evaluate_regression_predictions
from ml_engine.regression.feature_engineering import engineer_regression_features
from ml_engine.regression.model import build_regression_candidates
from ml_engine.utils.config import METRICS_DIR, TRAINED_MODELS_DIR, ensure_ml_directories
from ml_engine.utils.registry import register_model, write_json
from ml_engine.utils.sample_data_generator import generate_synthetic_valuation_dataset

logger = logging.getLogger("recyclens.ml.regression")


def train_and_compare_regressors(
    dataset_path: str | Path | None = None,
    version: str | None = None,
    test_size: float = 0.2,
    cv_folds: int = 5,
    seed: int = 42,
    generate_if_missing: bool = True,
) -> dict[str, Any]:
    """Train all available regression models, evaluate via CV & test split, pick best."""
    ensure_ml_directories()
    if version is None:
        version = f"reg-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"

    if dataset_path and Path(dataset_path).exists():
        df = pd.read_csv(dataset_path)
        is_dev = bool(df["is_synthetic"].any()) if "is_synthetic" in df.columns else False
        source_label = Path(dataset_path).name
    elif generate_if_missing:
        df = generate_synthetic_valuation_dataset(seed=seed)
        is_dev = True
        source_label = "synthetic_valuation_data.csv (labelled synthetic development dataset)"
    else:
        raise FileNotFoundError("Valuation training dataset not found.")

    x_all = engineer_regression_features(df)
    y_all = df["net_recovery_value"].astype(float).to_numpy()

    x_train, x_test, y_train, y_test = train_test_split(
        x_all, y_all, test_size=test_size, random_state=seed
    )

    candidates = build_regression_candidates(seed=seed)
    comparison: list[dict[str, Any]] = []
    fitted_models: dict[str, tuple[str, Any, dict[str, Any]]] = {}

    for key, (label, pipeline) in candidates.items():
        pipeline.fit(x_train, y_train)
        y_pred = np.clip(pipeline.predict(x_test), 0.0, None)
        test_metrics = evaluate_regression_predictions(y_test, y_pred)
        cv_metrics = compute_cross_validation_scores(pipeline, x_train, y_train, cv_folds=cv_folds, seed=seed)

        residuals = y_test - y_pred
        residual_std = float(np.std(residuals))

        combined_metrics = {
            "key": key,
            "name": label,
            **test_metrics,
            **cv_metrics,
            "residual_std": round(residual_std, 4),
        }
        comparison.append(combined_metrics)
        fitted_models[key] = (label, pipeline, combined_metrics)
        logger.info(
            "Regression [%s] R2=%.4f CV_R2=%.4f MAE=%.4f RMSE=%.4f",
            label,
            test_metrics["r2_score"],
            cv_metrics["cv_r2_mean"],
            test_metrics["mae"],
            test_metrics["rmse"],
        )

    # Select best model primarily by CV R2 mean, tie-broken by lowest RMSE
    comparison.sort(key=lambda m: (-m["cv_r2_mean"], m["rmse"]))
    best_meta = comparison[0]
    best_key = best_meta["key"]
    best_label, best_pipeline, _ = fitted_models[best_key]

    second_meta = comparison[1] if len(comparison) > 1 else None
    explanation = (
        f"Selected {best_label} because it achieved the highest {cv_folds}-fold cross-validated R² "
        f"({best_meta['cv_r2_mean']:.4f} ± {best_meta['cv_r2_std']:.4f}) with test RMSE "
        f"of ${best_meta['rmse']:.2f} and MAE of ${best_meta['mae']:.2f}."
    )
    if second_meta:
        explanation += (
            f" Outperformed runner-up {second_meta['name']} "
            f"(CV R² {second_meta['cv_r2_mean']:.4f}, RMSE ${second_meta['rmse']:.2f})."
        )

    artifact_path = TRAINED_MODELS_DIR / f"{version}.joblib"
    bundle = {
        "version": version,
        "selected_key": best_key,
        "selected_name": best_label,
        "pipeline": best_pipeline,
        "residual_std": best_meta["residual_std"],
        "comparison": comparison,
        "selection_explanation": explanation,
        "is_development_data": is_dev,
        "dataset_source": source_label,
        "sample_count": int(len(df)),
        "train_count": int(len(x_train)),
        "test_count": int(len(x_test)),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(bundle, artifact_path, compress=3)

    metrics_payload = {
        "selected_key": best_key,
        "selected_name": best_label,
        "selection_explanation": explanation,
        "best_metrics": best_meta,
        "comparison": comparison,
        "sample_count": int(len(df)),
        "train_count": int(len(x_train)),
        "test_count": int(len(x_test)),
        "is_development_data": is_dev,
        "dataset_source": source_label,
    }
    write_json(METRICS_DIR / f"{version}_regression.json", metrics_payload)

    register_model(
        task="regression",
        version=version,
        artifact_path=str(artifact_path),
        algorithm=best_label,
        metrics=metrics_payload,
        dataset_source=source_label,
        is_development_data=is_dev,
        set_active=True,
        extra={
            "selected_key": best_key,
            "comparison_count": len(comparison),
        },
    )

    return {
        "version": version,
        "artifact_path": str(artifact_path),
        "selected_name": best_label,
        "metrics": metrics_payload,
    }
