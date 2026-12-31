"""Material quality assessment record separating visual estimates from user inputs."""

from django.db import models

from apps.core.models import TimeStampedModel


class MaterialQuality(TimeStampedModel):
    GRADES = [
        ("premium", "Premium"),
        ("good", "Good"),
        ("average", "Average"),
        ("low", "Low"),
        ("rejected", "Rejected"),
    ]
    SURFACE_CONDITIONS = [
        ("pristine", "Pristine"),
        ("good", "Good"),
        ("worn", "Worn"),
        ("damaged", "Damaged"),
        ("degraded", "Degraded"),
    ]

    overall_score = models.DecimalField(max_digits=5, decimal_places=2)
    quality_grade = models.CharField(max_length=20, choices=GRADES, db_index=True)
    rate_multiplier = models.DecimalField(max_digits=5, decimal_places=4, default=1.0)
    estimated_recoverable_pct = models.DecimalField(max_digits=5, decimal_places=2, default=75.0)

    # User-provided / physically measured inputs
    contamination_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    dirt_dust_level = models.DecimalField(max_digits=5, decimal_places=2, default=10.0)
    moisture_level = models.DecimalField(max_digits=5, decimal_places=2, default=5.0)
    damage_level = models.DecimalField(max_digits=5, decimal_places=2, default=10.0)
    estimated_purity_pct = models.DecimalField(max_digits=5, decimal_places=2, default=90.0)
    mixed_materials_detected = models.BooleanField(default=False)
    reusable_condition = models.BooleanField(default=False)
    surface_condition = models.CharField(max_length=20, choices=SURFACE_CONDITIONS, default="good")
    measured_physically = models.BooleanField(default=False)
    inspector_notes = models.TextField(blank=True, default="")

    # Distinct visual indicators extracted by OpenCV
    visual_indicators = models.JSONField(default=dict, blank=True)
    factor_breakdown = models.JSONField(default=dict, blank=True)
    data_provenance_notice = models.TextField(blank=True, default="")

    def __str__(self) -> str:
        return f"{self.quality_grade.title()} ({self.overall_score}/100)"
