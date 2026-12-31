"""Class-balance diagnostics for locally imported material image datasets."""

from __future__ import annotations


def analyze_class_distribution(distribution: dict[str, int]) -> dict:
    if not distribution:
        return {"total": 0, "imbalance_ratio": 0.0, "warnings": ["Dataset is empty."], "balanced": False}
    non_zero = [v for v in distribution.values() if v > 0]
    total = sum(distribution.values())
    empty_classes = [k for k, v in distribution.items() if v == 0]
    warnings: list[str] = []
    if empty_classes:
        warnings.append(f"Empty classes detected: {', '.join(empty_classes)}")
    ratio = (max(non_zero) / min(non_zero)) if non_zero else 0.0
    if ratio > 3.0:
        warnings.append(f"High class imbalance ratio ({ratio:.1f}:1); consider augmentation or more samples.")
    low_classes = [k for k, v in distribution.items() if 0 < v < 10]
    if low_classes:
        warnings.append(f"Low sample count (<10) in: {', '.join(low_classes)}")
    return {
        "total": total,
        "min_class_count": min(distribution.values()),
        "max_class_count": max(distribution.values()),
        "imbalance_ratio": round(ratio, 2),
        "empty_classes": empty_classes,
        "balanced": not warnings,
        "warnings": warnings,
    }
