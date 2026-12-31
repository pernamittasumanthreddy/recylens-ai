"""Feature engineering for recyclable material recovery value regression."""

from __future__ import annotations

import numpy as np
import pandas as pd

NUMERIC_FEATURES = [
    "weight_kg",
    "quality_score",
    "contamination_pct",
    "recoverable_pct",
    "recovery_efficiency",
    "admin_rate_per_kg",
    "processing_cost_per_kg",
    "recoverable_weight_kg",
    "log_weight_kg",
    "quality_x_rate",
    "gross_formula_estimate",
    "net_formula_estimate",
]

CATEGORICAL_FEATURES = ["category", "subtype"]


def engineer_regression_features(df: pd.DataFrame) -> pd.DataFrame:
    """Compute domain-informed interaction features preserving formula transparency."""
    out = df.copy()
    out["weight_kg"] = out["weight_kg"].astype(float).clip(lower=0.001)
    out["quality_score"] = out["quality_score"].astype(float).clip(0.0, 100.0)
    out["contamination_pct"] = out["contamination_pct"].astype(float).clip(0.0, 100.0)
    out["recoverable_pct"] = out["recoverable_pct"].astype(float).clip(0.0, 100.0)
    out["recovery_efficiency"] = out["recovery_efficiency"].astype(float).clip(0.0, 1.0)
    out["admin_rate_per_kg"] = out["admin_rate_per_kg"].astype(float).clip(lower=0.0)
    out["processing_cost_per_kg"] = out["processing_cost_per_kg"].astype(float).clip(lower=0.0)

    out["recoverable_weight_kg"] = out["weight_kg"] * (out["recoverable_pct"] / 100.0)
    out["log_weight_kg"] = np.log1p(out["weight_kg"])
    quality_mult = np.clip(0.18 + 0.86 * (out["quality_score"] / 100.0), 0.10, 1.04)
    out["quality_x_rate"] = out["admin_rate_per_kg"] * quality_mult
    out["gross_formula_estimate"] = out["recoverable_weight_kg"] * out["quality_x_rate"]
    out["net_formula_estimate"] = (
        out["gross_formula_estimate"] - out["weight_kg"] * out["processing_cost_per_kg"]
    ).clip(lower=0.0)

    return out[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
