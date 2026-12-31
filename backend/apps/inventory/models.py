"""MaterialBatch and InventoryItem models."""

import secrets
from datetime import datetime, timezone

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel


def generate_batch_code() -> str:
    return f"BCH-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(2).upper()}"


class MaterialBatch(SoftDeleteModel):
    STATUS_CHOICES = [
        ("intake", "Intake"),
        ("sorting", "Sorting & Cleaning"),
        ("graded", "Graded & Ready"),
        ("baled", "Baled"),
        ("dispatched", "Dispatched"),
        ("sold", "Sold"),
    ]

    batch_code = models.CharField(max_length=40, unique=True, default=generate_batch_code)
    recycling_center = models.ForeignKey(
        "organizations.RecyclingCenter", on_delete=models.CASCADE, related_name="batches"
    )
    category = models.ForeignKey("materials.MaterialCategory", on_delete=models.PROTECT)
    subtype = models.ForeignKey("materials.MaterialSubtype", on_delete=models.PROTECT)
    assessments = models.ManyToManyField("valuation.MaterialAssessment", blank=True, related_name="batches")
    total_weight_kg = models.DecimalField(max_digits=14, decimal_places=4, default=0.0)
    average_quality_score = models.DecimalField(max_digits=5, decimal_places=2, default=75.0)
    estimated_value = models.DecimalField(max_digits=14, decimal_places=2, default=0.0)
    currency = models.CharField(max_length=8, default="USD")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="intake", db_index=True)
    storage_bay = models.CharField(max_length=60, blank=True, default="Bay A-01")
    notes = models.TextField(blank=True, default="")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.batch_code} — {self.subtype.name} ({self.total_weight_kg} kg)"


class InventoryItem(SoftDeleteModel):
    recycling_center = models.ForeignKey(
        "organizations.RecyclingCenter", on_delete=models.CASCADE, related_name="inventory_items"
    )
    subtype = models.ForeignKey(
        "materials.MaterialSubtype", on_delete=models.PROTECT, related_name="inventory_items"
    )
    quantity_kg = models.DecimalField(max_digits=14, decimal_places=4, default=0.0)
    reserved_kg = models.DecimalField(max_digits=14, decimal_places=4, default=0.0)
    reorder_threshold_kg = models.DecimalField(max_digits=14, decimal_places=4, default=50.0)
    storage_location = models.CharField(max_length=80, default="Main Warehouse")
    last_quality_grade = models.CharField(max_length=20, default="good")
    estimated_unit_value = models.DecimalField(max_digits=10, decimal_places=4, default=0.0)

    class Meta:
        unique_together = ("recycling_center", "subtype")
        ordering = ["recycling_center__name", "subtype__name"]

    @property
    def available_kg(self):
        return max(0, float(self.quantity_kg) - float(self.reserved_kg))

    def __str__(self) -> str:
        return f"{self.recycling_center.facility_code} / {self.subtype.code}: {self.quantity_kg} kg"
