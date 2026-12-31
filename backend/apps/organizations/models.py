"""Organization, RecyclingCenter, and ScrapDealer models."""

from django.db import models

from apps.core.models import SoftDeleteModel


class Organization(SoftDeleteModel):
    ORG_TYPES = [
        ("recycling_company", "Recycling Company"),
        ("municipality", "Municipality"),
        ("scrap_dealer", "Scrap Dealer Network"),
        ("enterprise", "Industrial Enterprise"),
        ("individual_business", "Individual / Small Business"),
    ]

    name = models.CharField(max_length=180, unique=True)
    org_type = models.CharField(max_length=40, choices=ORG_TYPES, default="recycling_company")
    registration_number = models.CharField(max_length=80, blank=True, default="")
    contact_email = models.EmailField(blank=True, default="")
    contact_phone = models.CharField(max_length=32, blank=True, default="")
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    country = models.CharField(max_length=100, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class RecyclingCenter(SoftDeleteModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.CASCADE, related_name="recycling_centers"
    )
    name = models.CharField(max_length=180)
    facility_code = models.CharField(max_length=40, unique=True)
    address = models.TextField(blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    capacity_tonnes_per_day = models.DecimalField(max_digits=10, decimal_places=2, default=10.0)
    accepted_categories = models.JSONField(default=list, blank=True)
    operating_hours = models.CharField(max_length=120, default="08:00 - 18:00 Mon-Sat")
    manager_name = models.CharField(max_length=140, blank=True, default="")
    contact_phone = models.CharField(max_length=32, blank=True, default="")
    is_operational = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.facility_code})"


class ScrapDealer(SoftDeleteModel):
    organization = models.ForeignKey(
        Organization, on_delete=models.SET_NULL, null=True, blank=True, related_name="scrap_dealers"
    )
    business_name = models.CharField(max_length=180)
    license_number = models.CharField(max_length=80, blank=True, default="")
    contact_person = models.CharField(max_length=140)
    email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=32, blank=True, default="")
    city = models.CharField(max_length=100, blank=True, default="")
    specialized_categories = models.JSONField(default=list, blank=True)
    reliability_rating = models.DecimalField(max_digits=3, decimal_places=2, default=4.2)
    is_verified = models.BooleanField(default=True)

    class Meta:
        ordering = ["business_name"]

    def __str__(self) -> str:
        return self.business_name
