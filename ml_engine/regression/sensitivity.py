"""What-if recovery value sensitivity scenarios for sorting/cleaning ROI."""

from __future__ import annotations

from ml_engine.regression.predict import predict_recovery_value


def compute_quality_uplift_scenarios(
    *,
    category: str,
    subtype: str,
    net_weight_kg: float,
    current_quality_score: float,
    current_contamination_pct: float,
    admin_rate_per_kg: float,
    processing_cost_per_kg: float,
) -> list[dict]:
    """Evaluate baseline vs pre-sorted vs premium cleaned scenarios transparently."""
    specs = [
        ("baseline", "Current Condition", current_quality_score, current_contamination_pct),
        ("cleaned", "After Cleaning & Sorting", min(92.0, current_quality_score + 12.0), max(2.0, current_contamination_pct - 10.0)),
        ("premium", "Target Premium Grade", max(current_quality_score, 90.0), min(current_contamination_pct, 4.0)),
    ]
    results = []
    baseline_val = None
    for key, label, q_score, contam in specs:
        rec_pct = max(5.0, min(98.0, (100.0 - contam) * (0.45 + 0.52 * (q_score / 100.0))))
        pred = predict_recovery_value(
            category=category,
            subtype=subtype,
            net_weight_kg=net_weight_kg,
            quality_score=q_score,
            contamination_pct=contam,
            recoverable_pct=rec_pct,
            admin_rate_per_kg=admin_rate_per_kg,
            processing_cost_per_kg=processing_cost_per_kg,
        )
        net_val = float(pred["estimated_net_recovery_value"])
        if baseline_val is None:
            baseline_val = net_val
        results.append(
            {
                "scenario": key,
                "label": label,
                "quality_score": round(q_score, 1),
                "contamination_pct": round(contam, 1),
                "estimated_net_value": round(net_val, 2),
                "uplift_vs_baseline": round(net_val - baseline_val, 2),
            }
        )
    return results
