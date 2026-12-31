"""Tests for valuation regression feature engineering."""

import numpy as np
import pandas as pd

from ml_engine.regression.feature_engineering import (
    CATEGORICAL_FEATURES,
    NUMERIC_FEATURES,
    engineer_regression_features,
)


def test_feature_engineering_columns_and_clipping():
    df = pd.DataFrame(
        [
            {
                "category": "metals",
                "subtype": "copper",
                "weight_kg": 0.0,
                "quality_score": 140.0,
                "contamination_pct": -5.0,
                "recoverable_pct": 80.0,
                "recovery_efficiency": 0.9,
                "admin_rate_per_kg": 7.5,
                "processing_cost_per_kg": 0.2,
            }
        ]
    )
    out = engineer_regression_features(df)
    assert list(out.columns) == NUMERIC_FEATURES + CATEGORICAL_FEATURES
    assert out["weight_kg"].iloc[0] > 0
    assert out["quality_score"].iloc[0] == 100.0
    assert out["contamination_pct"].iloc[0] == 0.0
    assert np.isfinite(out[NUMERIC_FEATURES].to_numpy()).all()
