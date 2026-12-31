"""Tests for transactional inventory stock adjustment and reorder checks."""

from decimal import Decimal

import pytest

from apps.inventory.models import InventoryItem
from apps.inventory.services import adjust_stock, find_low_stock_items
from apps.materials.models import MaterialCategory, MaterialSubtype
from apps.organizations.models import Organization, RecyclingCenter

pytestmark = pytest.mark.django_db


def test_adjust_stock_and_low_stock_detection():
    org = Organization.objects.create(name="InvOrg")
    center = RecyclingCenter.objects.create(organization=org, name="Hub", facility_code="INV-1")
    cat = MaterialCategory.objects.create(code="metals", name="Metals")
    sub = MaterialSubtype.objects.create(category=cat, code="aluminium", name="Aluminium")
    item = InventoryItem.objects.create(
        recycling_center=center,
        subtype=sub,
        quantity_kg=Decimal("100.0"),
        reserved_kg=Decimal("20.0"),
        reorder_threshold_kg=Decimal("50.0"),
    )

    updated = adjust_stock(item, -40.0)
    assert float(updated.quantity_kg) == 60.0
    assert len(find_low_stock_items(center)) == 1

    with pytest.raises(ValueError):
        adjust_stock(item, -200.0)
