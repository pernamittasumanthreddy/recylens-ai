"""Material category, subtype, uploaded image, and admin-maintained rate models."""

from __future__ import annotations

import os
import uuid

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel, TimeStampedModel


def material_image_upload_path(instance, filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower() or ".jpg"
    return f"uploads/{uuid.uuid4().hex}{ext}"


class MaterialCategory(SoftDeleteModel):
    code = models.CharField(max_length=40, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    default_processing_cost_per_kg = models.DecimalField(max_digits=10, decimal_places=4, default=0.10)
    color_hex = models.CharField(max_length=16, default="#2E5A43")
    icon_name = models.CharField(max_length=50, default="Recycle")
    handling_guidelines = models.TextField(blank=True, default="")
    is_hazardous = models.BooleanField(default=False)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Material categories"

    def __str__(self) -> str:
        return self.name


class MaterialSubtype(SoftDeleteModel):
    category = models.ForeignKey(
        MaterialCategory, on_delete=models.CASCADE, related_name="subtypes"
    )
    code = models.CharField(max_length=50, unique=True, db_index=True)
    name = models.CharField(max_length=120)
    resin_or_grade_code = models.CharField(max_length=32, blank=True, default="")
    description = models.TextField(blank=True, default="")
    typical_recovery_rate_pct = models.DecimalField(max_digits=5, decimal_places=2, default=75.0)
    environmental_co2_saved_per_kg = models.DecimalField(
        max_digits=6, decimal_places=2, default=1.5, help_text="Illustrative kg CO2e saved per kg recycled"
    )

    class Meta:
        ordering = ["category__sort_order", "name"]

    def __str__(self) -> str:
        return f"{self.category.name} — {self.name}"


class MaterialRate(TimeStampedModel):
    """Administrator-maintained local pricing rate for a material subtype."""

    subtype = models.OneToOneField(
        MaterialSubtype, on_delete=models.CASCADE, related_name="current_rate"
    )
    rate_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    processing_cost_per_kg = models.DecimalField(max_digits=10, decimal_places=4, default=0.10)
    currency = models.CharField(max_length=8, default="USD")
    source_label = models.CharField(
        max_length=120,
        default="Administrator Baseline Rate (Local)",
        help_text="Explicitly labels local rate source; never fetched from external APIs.",
    )
    notes = models.TextField(blank=True, default="")
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="rate_updates"
    )

    class Meta:
        ordering = ["subtype__category__sort_order", "subtype__name"]

    def __str__(self) -> str:
        return f"{self.subtype.code}: {self.currency} {self.rate_per_kg}/kg"


class MaterialRateHistory(TimeStampedModel):
    """Historical log of every local material rate change."""

    subtype = models.ForeignKey(
        MaterialSubtype, on_delete=models.CASCADE, related_name="rate_history"
    )
    previous_rate_per_kg = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    new_rate_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    processing_cost_per_kg = models.DecimalField(max_digits=10, decimal_places=4, default=0.10)
    currency = models.CharField(max_length=8, default="USD")
    reason = models.CharField(max_length=255, blank=True, default="Manual admin update")
    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["subtype", "created_at"])]


class MaterialImage(TimeStampedModel):
    """Locally stored recyclable material photograph with integrity checksum."""

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="uploaded_images"
    )
    image = models.ImageField(upload_to=material_image_upload_path)
    original_filename = models.CharField(max_length=255)
    file_size_bytes = models.PositiveIntegerField(default=0)
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    mime_type = models.CharField(max_length=64, default="image/jpeg")
    sha256_hash = models.CharField(max_length=64, db_index=True, blank=True, default="")
    preprocessing_meta = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.original_filename} ({self.sha256_hash[:8]})"
