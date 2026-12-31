"""Domain service for manual quality score corrections."""

from __future__ import annotations

from decimal import Decimal

from apps.quality.models import MaterialQuality
from ml_engine.quality.quality_assessment import grade_from_score


def apply_manual_quality_correction(
    quality: MaterialQuality,
    new_score: float,
    inspector_notes: str = "",
) -> MaterialQuality:
    bounded = max(0.0, min(100.0, float(new_score)))
    grade, multiplier = grade_from_score(bounded)
    quality.overall_score = Decimal(str(round(bounded, 2)))
    quality.quality_grade = grade
    quality.rate_multiplier = Decimal(str(round(multiplier, 4)))
    quality.measured_physically = True
    if inspector_notes:
        quality.inspector_notes = inspector_notes
    quality.save(
        update_fields=[
            "overall_score",
            "quality_grade",
            "rate_multiplier",
            "measured_physically",
            "inspector_notes",
            "updated_at",
        ]
    )
    return quality
