"""Quantity, ValuationPrediction, and master MaterialAssessment models."""

from __future__ import annotations

import secrets
from datetime import datetime, timezone

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimeStampedModel


def generate_reference_code() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = secrets.token_hex(3).upper()
    return f"RCL-{stamp}-{suffix}"


class MaterialQuantity(TimeStampedModel):
    UNITS = [
        ("g", "Grams (g)"),
        ("kg", "Kilograms (kg)"),
        ("t", "Metric Tonnes (t)"),
    ]

    entered_value = models.DecimalField(max_digits=14, decimal_places=4)
    entered_unit = models.CharField(max_length=12, choices=UNITS, default="kg")
    gross_weight_kg = models.DecimalField(max_digits=14, decimal_places=4)
    packaging_weight_kg = models.DecimalField(max_digits=14, decimal_places=4, default=0.0)
    net_weight_kg = models.DecimalField(max_digits=14, decimal_places=4)
    item_count = models.PositiveIntegerField(default=1)
    dimensions_text = models.CharField(max_length=120, blank=True, default="")
    contamination_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0.0)

    def __str__(self) -> str:
        return f"{self.net_weight_kg} kg net ({self.entered_value} {self.entered_unit})"


class ValuationPrediction(TimeStampedModel):
    SOURCES = [
        ("trained_regression_model", "Trained Local Regression Model"),
        ("deterministic_formula_fallback", "Transparent Formula Fallback"),
    ]

    prediction_source = models.CharField(max_length=40, choices=SOURCES)
    model_version = models.CharField(max_length=80, blank=True, default="")
    model_algorithm = models.CharField(max_length=140, blank=True, default="")
    is_development_model = models.BooleanField(default=True)
    rate_source = models.CharField(max_length=120, default="Administrator Local Rate")

    currency = models.CharField(max_length=8, default="USD")
    base_material_rate_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    quality_multiplier = models.DecimalField(max_digits=6, decimal_places=4, default=1.0)
    quality_adjusted_rate_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    processing_cost_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    recovery_efficiency = models.DecimalField(max_digits=6, decimal_places=4, default=0.8)

    recoverable_pct = models.DecimalField(max_digits=5, decimal_places=2)
    recoverable_weight_kg = models.DecimalField(max_digits=14, decimal_places=4)
    material_loss_kg = models.DecimalField(max_digits=14, decimal_places=4, default=0.0)

    gross_material_value = models.DecimalField(max_digits=14, decimal_places=2)
    processing_cost = models.DecimalField(max_digits=14, decimal_places=2)
    formula_net_value = models.DecimalField(max_digits=14, decimal_places=2)
    estimated_net_recovery_value = models.DecimalField(max_digits=14, decimal_places=2)
    confidence_range_low = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)
    confidence_range_high = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)

    formula_breakdown = models.JSONField(default=dict, blank=True)
    disclaimer = models.TextField(blank=True, default="")

    def __str__(self) -> str:
        return f"{self.currency} {self.estimated_net_recovery_value} ({self.model_algorithm})"


class MaterialAssessment(SoftDeleteModel):
    """Master record linking image, CNN classification, quality, quantity, valuation, and advice."""

    STATUS_CHOICES = [
        ("uploaded", "Image Uploaded"),
        ("preprocessing", "Preprocessing"),
        ("classified", "Classified"),
        ("assessed", "Quality Assessed"),
        ("completed", "Valuation Complete"),
        ("corrected", "Manually Corrected"),
        ("failed", "Failed"),
    ]

    reference_code = models.CharField(
        max_length=40, unique=True, default=generate_reference_code, db_index=True
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assessments"
    )
    organization = models.ForeignKey(
        "organizations.Organization",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assessments",
    )
    recycling_center = models.ForeignKey(
        "organizations.RecyclingCenter",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assessments",
    )

    image = models.ForeignKey(
        "materials.MaterialImage",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assessments",
    )
    category = models.ForeignKey(
        "materials.MaterialCategory", on_delete=models.PROTECT, related_name="assessments"
    )
    subtype = models.ForeignKey(
        "materials.MaterialSubtype", on_delete=models.PROTECT, related_name="assessments"
    )
    quality = models.OneToOneField(
        "quality.MaterialQuality", on_delete=models.CASCADE, related_name="assessment"
    )
    quantity = models.OneToOneField(
        MaterialQuantity, on_delete=models.CASCADE, related_name="assessment"
    )
    valuation = models.OneToOneField(
        ValuationPrediction, on_delete=models.CASCADE, related_name="assessment"
    )
    recommendation = models.OneToOneField(
        "recommendations.RecoveryRecommendation", on_delete=models.CASCADE, related_name="assessment"
    )

    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="completed", db_index=True)

    # Classification details snapshot
    predicted_category_code = models.CharField(max_length=50, db_index=True)
    predicted_subtype_code = models.CharField(max_length=60, blank=True, default="")
    classification_confidence = models.FloatField(default=0.0)
    confidence_band = models.CharField(max_length=20, default="moderate")
    class_probabilities = models.JSONField(default=dict, blank=True)
    component_predictions = models.JSONField(default=dict, blank=True)
    classifier_model_version = models.CharField(max_length=80, blank=True, default="")
    classifier_is_dev_model = models.BooleanField(default=True)
    uncertainty_warning = models.BooleanField(default=False)
    uncertainty_message = models.TextField(blank=True, default="")
    was_manually_corrected = models.BooleanField(default=False)

    # Processing trace (real backend step timings)
    pipeline_trace = models.JSONField(default=list, blank=True)
    total_processing_ms = models.PositiveIntegerField(default=0)
    title = models.CharField(max_length=180, blank=True, default="")
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["category", "created_at"]),
            models.Index(fields=["user", "created_at"]),
            models.Index(fields=["status", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.reference_code} — {self.subtype.name} (${self.valuation.estimated_net_recovery_value})"
