"""Transactional inventory adjustment and reorder alert helpers."""

from __future__ import annotations

from decimal import Decimal

from django.db import transaction

from apps.inventory.models import InventoryItem


@transaction.atomic
def adjust_stock(item: InventoryItem, delta_kg: float) -> InventoryItem:
    locked = InventoryItem.objects.select_for_update().get(pk=item.pk)
    new_qty = Decimal(str(locked.quantity_kg)) + Decimal(str(delta_kg))
    if new_qty < Decimal("0"):
        raise ValueError(
            f"Insufficient stock for {locked.subtype.code}: available {locked.quantity_kg} kg, delta {delta_kg} kg."
        )
    locked.quantity_kg = new_qty
    locked.save(update_fields=["quantity_kg", "updated_at"])
    return locked


def find_low_stock_items(recycling_center=None) -> list[InventoryItem]:
    qs = InventoryItem.objects.select_related("recycling_center", "subtype")
    if recycling_center is not None:
        qs = qs.filter(recycling_center=recycling_center)
    return [item for item in qs if item.available_kg <= float(item.reorder_threshold_kg)]
