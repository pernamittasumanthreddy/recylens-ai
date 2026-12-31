"""Regression algorithm suite for recyclable recovery value estimation."""

from __future__ import annotations

import importlib.util
from typing import Any

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor

from ml_engine.regression.feature_engineering import CATEGORICAL_FEATURES, NUMERIC_FEATURES


def build_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
        ]
    )


def build_regression_candidates(seed: int = 42) -> dict[str, tuple[str, Pipeline]]:
    """Build all 5 regression candidate pipelines (including XGBoost when installed)."""
    candidates: dict[str, tuple[str, Pipeline]] = {
        "linear_regression": (
            "Linear Regression",
            Pipeline([("prep", build_preprocessor()), ("model", LinearRegression())]),
        ),
        "decision_tree": (
            "Decision Tree Regressor",
            Pipeline(
                [
                    ("prep", build_preprocessor()),
                    ("model", DecisionTreeRegressor(max_depth=12, min_samples_leaf=4, random_state=seed)),
                ]
            ),
        ),
        "random_forest": (
            "Random Forest Regressor",
            Pipeline(
                [
                    ("prep", build_preprocessor()),
                    (
                        "model",
                        RandomForestRegressor(
                            n_estimators=180,
                            max_depth=18,
                            min_samples_leaf=2,
                            random_state=seed,
                            n_jobs=-1,
                        ),
                    ),
                ]
            ),
        ),
        "gradient_boosting": (
            "Gradient Boosting Regressor",
            Pipeline(
                [
                    ("prep", build_preprocessor()),
                    (
                        "model",
                        GradientBoostingRegressor(
                            n_estimators=180,
                            learning_rate=0.06,
                            max_depth=4,
                            random_state=seed,
                        ),
                    ),
                ]
            ),
        ),
    }

    if importlib.util.find_spec("xgboost") is not None:
        from xgboost import XGBRegressor

        candidates["xgboost"] = (
            "XGBoost Regressor",
            Pipeline(
                [
                    ("prep", build_preprocessor()),
                    (
                        "model",
                        XGBRegressor(
                            n_estimators=220,
                            learning_rate=0.05,
                            max_depth=5,
                            subsample=0.85,
                            colsample_bytree=0.85,
                            random_state=seed,
                            n_jobs=4,
                            verbosity=0,
                        ),
                    ),
                ]
            ),
        )

    return candidates


def list_available_regressors() -> list[dict[str, Any]]:
    candidates = build_regression_candidates()
    return [{"key": key, "name": label} for key, (label, _) in candidates.items()]
