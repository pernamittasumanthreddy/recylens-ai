"""Local recovery value prediction combining transparent formula & trained regression."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from ml_engine.regression.feature_engineering import engineer_regression_features
from ml_engine.utils.config import (
    DEFAULT_PROCESSING_COST_PER_KG,
    DEFAULT_REFERENCE_RATES,
    UNIT_CONVERSION_TO_KG,
)
from ml_engine.utils.registry import get_active_model_entry

logger = logging.getLogger("recyclens.ml.regression.predict")

_REG_CACHE: dict[str, dict[str, Any]] = {}


def clear_regressor_cache() -> None:
    _REG_CACHE.clear()


def convert_to_kg(value: float, unit: str) -> float:
    key = unit.strip().lower()
    factor = UNIT_CONVERSION_TO_KG.get(key)
    if factor is None:
        raise ValueError(f"Unsupported weight unit '{unit}'. Use g, kg, or tonnes.")
    return round(float(value) * factor, 4)


def load_active_regressor() -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    entry = get_active_model_entry("regression")
    if not entry:
        return None, None
    artifact_path = Path(entry["artifact_path"])
    if not artifact_path.exists():
        logger.warning("Registered regressor artifact missing: %s", artifact_path)
        return None, entry
    cache_key = str(artifact_path)
    if cache_key not in _REG_CACHE:
        _REG_CACHE[cache_key] = joblib.load(artifact_path)
    return _REG_CACHE[cache_key], entry


def predict_recovery_value(
    *,
    category: str,
    subtype: str,
    net_weight_kg: float,
    quality_score: float,
    contamination_pct: float,
    recoverable_pct: float,
    admin_rate_per_kg: float | None = None,
    processing_cost_per_kg: float | None = None,
    recovery_efficiency: float | None = None,
    rate_multiplier: float | None = None,
    rate_source: str = "admin_local_rate",
) -> dict[str, Any]:
    """Predict gross value, processing cost, and net recovery value transparently."""
    weight_kg = max(0.001, float(net_weight_kg))
    q_score = float(np.clip(quality_score, 0.0, 100.0))
    contam = float(np.clip(contamination_pct, 0.0, 100.0))
    rec_pct = float(np.clip(recoverable_pct, 0.0, 100.0))

    rate = (
        float(admin_rate_per_kg)
        if admin_rate_per_kg is not None
        else float(DEFAULT_REFERENCE_RATES.get(subtype, 0.20))
    )
    proc_cost_kg = (
        float(processing_cost_per_kg)
        if processing_cost_per_kg is not None
        else float(DEFAULT_PROCESSING_COST_PER_KG.get(category, 0.10))
    )
    efficiency = (
        float(np.clip(recovery_efficiency, 0.1, 1.0))
        if recovery_efficiency is not None
        else float(np.clip(0.45 + 0.50 * (q_score / 100.0), 0.10, 0.98))
    )

    q_mult = (
        float(rate_multiplier)
        if rate_multiplier is not None
        else float(np.clip(0.18 + 0.86 * (q_score / 100.0), 0.10, 1.04))
    )
    quality_adjusted_rate = rate * q_mult
    recoverable_weight_kg = weight_kg * (rec_pct / 100.0)
    processing_cost = weight_kg * proc_cost_kg
    formula_gross = recoverable_weight_kg * quality_adjusted_rate
    formula_net = max(0.0, formula_gross - processing_cost)

    bundle, entry = load_active_regressor()
    if bundle is not None:
        row = pd.DataFrame(
            [
                {
                    "category": category,
                    "subtype": subtype,
                    "weight_kg": weight_kg,
                    "quality_score": q_score,
                    "contamination_pct": contam,
                    "recoverable_pct": rec_pct,
                    "recovery_efficiency": efficiency,
                    "admin_rate_per_kg": rate,
                    "processing_cost_per_kg": proc_cost_kg,
                }
            ]
        )
        feats = engineer_regression_features(row)
        ml_net_raw = float(np.clip(bundle["pipeline"].predict(feats)[0], 0.0, None))
        # Ensure reasonable bounding relative to transparent formula for out-of-distribution weights
        residual_std = float(bundle.get("residual_std", max(0.5, formula_net * 0.08)))
        uncertainty_band = max(0.25, min(residual_std * 0.6, ml_net_raw * 0.18 + 0.25))
        predicted_net = round(ml_net_raw, 2)
        low_estimate = round(max(0.0, predicted_net - uncertainty_band), 2)
        high_estimate = round(predicted_net + uncertainty_band, 2)
        prediction_source = "trained_regression_model"
        model_version = bundle.get("version") or (entry["version"] if entry else None)
        model_algorithm = bundle.get("selected_name", "Regression Ensemble")
        is_dev = bool(bundle.get("is_development_data", False))
    else:
        predicted_net = round(formula_net, 2)
        low_estimate = round(max(0.0, formula_net * 0.88), 2)
        high_estimate = round(formula_net * 1.12, 2)
        prediction_source = "deterministic_formula_fallback"
        model_version = None
        model_algorithm = "Transparent Formula (No Trained Regressor Active)"
        is_dev = True

    gross_value = round(formula_gross, 2)
    processing_cost_rounded = round(processing_cost, 2)

    return {
        "prediction_source": prediction_source,
        "model_version": model_version,
        "model_algorithm": model_algorithm,
        "is_development_model": is_dev,
        "rate_source": rate_source,
        "gross_material_value": gross_value,
        "processing_cost": processing_cost_rounded,
        "formula_net_value": round(formula_net, 2),
        "estimated_net_recovery_value": predicted_net,
        "confidence_range_low": low_estimate,
        "confidence_range_high": high_estimate,
        "recoverable_weight_kg": round(recoverable_weight_kg, 4),
        "recoverable_pct": round(rec_pct, 2),
        "material_loss_kg": round(max(0.0, weight_kg - recoverable_weight_kg), 4),
        "base_material_rate_per_kg": round(rate, 4),
        "quality_multiplier": round(q_mult, 4),
        "quality_adjusted_rate_per_kg": round(quality_adjusted_rate, 4),
        "processing_cost_per_kg": round(proc_cost_kg, 4),
        "recovery_efficiency": round(efficiency, 4),
        "formula_breakdown": {
            "gross_formula": "Recoverable Weight (kg) × Quality-Adjusted Rate ($/kg)",
            "gross_expression": f"{recoverable_weight_kg:.2f} kg × ${quality_adjusted_rate:.4f}/kg = ${gross_value:.2f}",
            "net_formula": "Gross Material Value − Processing Cost",
            "net_expression": f"${gross_value:.2f} − ${processing_cost_rounded:.2f} = ${formula_net:.2f}",
            "ml_adjusted_note": (
                f"Local {model_algorithm} adjusted estimate: ${predicted_net:.2f} "
                f"(range ${low_estimate:.2f} – ${high_estimate:.2f})."
            ),
        },
        "disclaimer": (
            "Estimated recovery values use administrator-maintained local rates and "
            + (
                "a model trained on clearly labelled synthetic development data. Not live market quotes."
                if is_dev
                else "a locally trained regression model. Confirm final purchase rates during physical grading."
            )
        ),
    }
