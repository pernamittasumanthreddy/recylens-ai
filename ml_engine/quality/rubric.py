"""Transparent quality grading rubric and category weight profiles."""

from __future__ import annotations

CATEGORY_WEIGHTS: dict[str, dict[str, float]] = {
    "paper": {"moisture": 0.24, "contamination": 0.24, "purity": 0.18, "damage": 0.12, "dirt": 0.12, "surface": 0.10},
    "electronic_waste": {"moisture": 0.22, "contamination": 0.18, "purity": 0.22, "damage": 0.20, "dirt": 0.08, "surface": 0.10},
    "metals": {"moisture": 0.08, "contamination": 0.28, "purity": 0.30, "damage": 0.10, "dirt": 0.14, "surface": 0.10},
    "default": {"moisture": 0.14, "contamination": 0.26, "purity": 0.24, "damage": 0.14, "dirt": 0.12, "surface": 0.10},
}

GRADE_DESCRIPTIONS: dict[str, dict] = {
    "premium": {"range": "85–100", "multiplier": 1.00, "summary": "Clean, single-stream feedstock ready for highest-tier recovery."},
    "good": {"range": "70–84", "multiplier": 0.88, "summary": "Minor wear or dust; suitable for standard recycling intake."},
    "average": {"range": "50–69", "multiplier": 0.72, "summary": "Moderate contamination or mixing; cleaning/pre-sorting advised."},
    "low": {"range": "25–49", "multiplier": 0.48, "summary": "Significant degradation; value heavily discounted for rework."},
    "rejected": {"range": "0–24", "multiplier": 0.10, "summary": "Below viable recovery threshold; isolate salvageable items only."},
}


def get_weights_for_category(category: str) -> dict[str, float]:
    return dict(CATEGORY_WEIGHTS.get(category, CATEGORY_WEIGHTS["default"]))
