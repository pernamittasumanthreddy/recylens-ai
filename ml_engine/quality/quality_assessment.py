"""Material quality scoring engine combining visual screening and user observations."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np

from ml_engine.classification.preprocessing import PreprocessedImage
from ml_engine.quality.feature_extraction import extract_quality_visual_features
from ml_engine.utils.config import QUALITY_GRADES


@dataclass
class UserQualityInputs:
    contamination_pct: float = 0.0  # 0..100 user-observed/measured
    dirt_dust_level: float = 10.0  # 0..100
    moisture_level: float = 5.0  # 0..100
    damage_level: float = 10.0  # 0..100
    estimated_purity_pct: float = 90.0  # 0..100
    mixed_materials_detected: bool = False
    reusable_condition: bool = False
    surface_condition: str = "good"  # pristine, good, worn, damaged, degraded
    measured_physically: bool = False
    inspector_notes: str = ""
    extra_factors: dict[str, Any] = field(default_factory=dict)


SURFACE_CONDITION_SCORES = {
    "pristine": 98.0,
    "good": 84.0,
    "worn": 64.0,
    "damaged": 40.0,
    "degraded": 18.0,
}


def grade_from_score(score: float) -> tuple[str, float]:
    """Map numeric score (0-100) to quality category and rate adjustment multiplier."""
    bounded = float(np.clip(score, 0.0, 100.0))
    for grade, low, high, multiplier in QUALITY_GRADES:
        if low <= bounded <= high:
            return grade, multiplier
    if bounded >= 85:
        return "premium", 1.00
    return "rejected", 0.10


def assess_material_quality(
    preprocessed: PreprocessedImage | None = None,
    user_inputs: UserQualityInputs | None = None,
    category: str | None = None,
) -> dict[str, Any]:
    """Calculate transparent 0-100 material quality score separating visual vs user inputs."""
    ui = user_inputs or UserQualityInputs()
    visual = extract_quality_visual_features(preprocessed) if preprocessed is not None else None

    # Clamp user-entered numeric values safely
    contamination = float(np.clip(ui.contamination_pct, 0.0, 100.0))
    dirt = float(np.clip(ui.dirt_dust_level, 0.0, 100.0))
    moisture = float(np.clip(ui.moisture_level, 0.0, 100.0))
    damage = float(np.clip(ui.damage_level, 0.0, 100.0))
    purity = float(np.clip(ui.estimated_purity_pct, 0.0, 100.0))
    surface_score = SURFACE_CONDITION_SCORES.get(ui.surface_condition.lower(), 75.0)

    # Blend visual indicators gently (never override physical inspector inputs!)
    if visual is not None:
        vis_clean_score = 100.0 - (
            0.35 * visual["dirt_indicator"]
            + 0.30 * visual["mixture_indicator"]
            + 0.25 * visual["damage_indicator"]
            + 0.10 * visual["moisture_proxy"]
        )
        vis_clean_score = float(np.clip(vis_clean_score, 15.0, 98.0))
        visual_weight = 0.18 if ui.measured_physically else 0.30
    else:
        vis_clean_score = 75.0
        visual_weight = 0.0

    # Weighted human-reported / physically measured score
    contamination_score = 100.0 - contamination
    dirt_score = 100.0 - dirt
    moisture_score = 100.0 - moisture
    damage_score = 100.0 - damage

    # Category sensitivity adjustments (e.g. paper & e-waste are more moisture-sensitive)
    if category == "paper":
        moisture_w, contam_w, purity_w, dmg_w, dirt_w, surf_w = 0.24, 0.24, 0.18, 0.12, 0.12, 0.10
    elif category == "electronic_waste":
        moisture_w, contam_w, purity_w, dmg_w, dirt_w, surf_w = 0.22, 0.18, 0.22, 0.20, 0.08, 0.10
    elif category == "metals":
        moisture_w, contam_w, purity_w, dmg_w, dirt_w, surf_w = 0.08, 0.28, 0.30, 0.10, 0.14, 0.10
    else:
        moisture_w, contam_w, purity_w, dmg_w, dirt_w, surf_w = 0.14, 0.26, 0.24, 0.14, 0.12, 0.10

    reported_score = (
        moisture_w * moisture_score
        + contam_w * contamination_score
        + purity_w * purity
        + dmg_w * damage_score
        + dirt_w * dirt_score
        + surf_w * surface_score
    )

    if ui.mixed_materials_detected:
        reported_score -= 10.0
    if ui.reusable_condition and contamination < 15.0 and damage < 25.0:
        reported_score += 5.0

    reported_score = float(np.clip(reported_score, 0.0, 100.0))

    final_score = (1.0 - visual_weight) * reported_score + visual_weight * vis_clean_score
    if contamination >= 70.0:
        final_score = min(final_score, 24.0)
    final_score = round(float(np.clip(final_score, 0.0, 100.0)), 2)

    grade, rate_multiplier = grade_from_score(final_score)

    # Compute recoverable percentage estimate from score & contamination
    base_recoverable = max(0.0, 100.0 - contamination)
    recovery_efficiency = 0.45 + 0.52 * (final_score / 100.0)
    if grade == "rejected":
        recovery_efficiency = 0.10
    recoverable_pct = round(float(np.clip(base_recoverable * recovery_efficiency, 0.0, 99.0)), 2)

    return {
        "overall_score": final_score,
        "quality_grade": grade,
        "rate_multiplier": round(rate_multiplier, 4),
        "estimated_recoverable_pct": recoverable_pct,
        "factor_breakdown": {
            "contamination_score": round(contamination_score, 2),
            "dirt_dust_score": round(dirt_score, 2),
            "moisture_score": round(moisture_score, 2),
            "damage_score": round(damage_score, 2),
            "purity_score": round(purity, 2),
            "surface_condition_score": round(surface_score, 2),
            "visual_screening_score": round(vis_clean_score, 2) if visual else None,
            "reported_component_score": round(reported_score, 2),
        },
        "visual_indicators": visual,
        "user_inputs": {
            "contamination_pct": contamination,
            "dirt_dust_level": dirt,
            "moisture_level": moisture,
            "damage_level": damage,
            "estimated_purity_pct": purity,
            "mixed_materials_detected": ui.mixed_materials_detected,
            "reusable_condition": ui.reusable_condition,
            "surface_condition": ui.surface_condition,
            "measured_physically": ui.measured_physically,
            "inspector_notes": ui.inspector_notes,
        },
        "data_provenance_notice": (
            "Visual indicators derived from photography are screening estimates only and cannot determine "
            "chemical purity, exact moisture percentage, or internal composition. "
            + (
                "Physical measurements supplied by user were prioritized."
                if ui.measured_physically
                else "Enter physical inspection readings to refine grading accuracy."
            )
        ),
    }
