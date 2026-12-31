"""Transaction, PurchaseRecord, and SalesRecord models."""

import secrets
from datetime import datetime, timezone

from django.conf import settings
from django.db import models

from apps.core.models import SoftDeleteModel


def generate_tx_code(prefix: str = "TX") -> str:
    return f"{prefix}-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{secrets.token_hex(2).upper()}"


class Transaction(SoftDeleteModel):
    TYPES = [
        ("purchase", "Purchase Intake"),
        ("sale", "Material Sale"),
        ("adjustment", "Inventory Adjustment"),
    ]
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    tx_code = models.CharField(max_length=40, unique=True, default=generate_tx_code)
    tx_type = models.CharField(max_length=20, choices=TYPES, db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="completed")
    subtype = models.ForeignKey("materials.MaterialSubtype", on_delete=models.PROTECT)
    recycling_center = models.ForeignKey(
        "organizations.RecyclingCenter", on_delete=models.SET_NULL, null=True, blank=True
    )
    scrap_dealer = models.ForeignKey(
        "organizations.ScrapDealer", on_delete=models.SET_NULL, null=True, blank=True
    )
    assessment = models.ForeignKey(
        "valuation.MaterialAssessment", on_delete=models.SET_NULL, null=True, blank=True
    )
    weight_kg = models.DecimalField(max_digits=14, decimal_places=4)
    unit_price_per_kg = models.DecimalField(max_digits=10, decimal_places=4)
    total_amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=8, default="USD")
    counterparty_name = models.CharField(max_length=160, blank=True, default="")
    notes = models.TextField(blank=True, default="")
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["tx_type", "created_at"])]

    def save(self, *args, **kwargs):
        if not self.total_amount:
            self.total_amount = round(float(self.weight_kg) * float(self.unit_price_per_kg), 2)
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.tx_code} ({self.tx_type}) {self.currency} {self.total_amount}"


class PurchaseRecord(SoftDeleteModel):
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name="purchase_detail")
    supplier_name = models.CharField(max_length=160)
    invoice_number = models.CharField(max_length=80, blank=True, default="")
    payment_status = models.CharField(max_length=30, default="paid")


class SalesRecord(SoftDeleteModel):
    transaction = models.OneToOneField(Transaction, on_delete=models.CASCADE, related_name="sales_detail")
    buyer_name = models.CharField(max_length=160)
    dispatch_reference = models.CharField(max_length=80, blank=True, default="")
    payment_status = models.CharField(max_length=30, default="settled")
