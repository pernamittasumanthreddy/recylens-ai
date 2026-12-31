"""Recovery recommendation model and rule-based intelligence engine."""

from django.db import models

from apps.core.models import TimeStampedModel


class RecoveryRecommendation(TimeStampedModel):
    METHODS = [
        ("direct_recycling", "Direct Recycling"),
        ("material_separation", "Material Separation"),
        ("cleaning_and_sorting", "Cleaning & Sorting"),
        ("reuse", "Direct Reuse"),
        ("refurbishment", "Refurbishment"),
        ("specialized_recycling", "Specialized Recycling"),
        ("safe_handling", "Safe Handling & Containment"),
        ("rejection", "Reject / Non-Recoverable"),
    ]

    method = models.CharField(max_length=40, choices=METHODS)
    method_label = models.CharField(max_length=100)
    priority = models.CharField(max_length=20, default="normal")  # high, normal, caution
    reason = models.TextField()
    estimated_recoverable_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    estimated_material_loss_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)
    quality_improvement_tips = models.JSONField(default=list, blank=True)
    safety_notes = models.TextField(blank=True, default="")
    downstream_applications = models.JSONField(default=list, blank=True)
    rule_code = models.CharField(max_length=60, default="standard_rule_v1")

    def __str__(self) -> str:
        return f"{self.method_label} ({self.estimated_recoverable_pct}%)"
