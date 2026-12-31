"""Prediction uncertainty diagnostics via Shannon entropy and top-2 margin."""

from __future__ import annotations

import numpy as np


def compute_uncertainty_metrics(probabilities: dict[str, float]) -> dict:
    if not probabilities:
        return {"entropy_normalized": 1.0, "top2_margin": 0.0, "needs_manual_review": True}
    vals = np.array(list(probabilities.values()), dtype=np.float64)
    vals = np.clip(vals, 0.0, 1.0)
    total = float(vals.sum())
    if total <= 0:
        return {"entropy_normalized": 1.0, "top2_margin": 0.0, "needs_manual_review": True}
    p = vals / total
    k = len(p)
    entropy = float(-np.sum(p * np.log2(p + 1e-12)))
    norm_entropy = float(entropy / np.log2(k)) if k > 1 else 0.0
    sorted_p = np.sort(p)
    margin = float(sorted_p[-1] - sorted_p[-2]) if k >= 2 else float(sorted_p[-1])
    needs_review = bool(sorted_p[-1] < 0.65 or margin < 0.20 or norm_entropy > 0.65)
    return {
        "entropy_normalized": round(norm_entropy, 4),
        "top2_margin": round(margin, 4),
        "top1_probability": round(float(sorted_p[-1]), 4),
        "needs_manual_review": needs_review,
    }
