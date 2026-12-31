"""Tests for commercial transaction ledger margin calculations."""

from decimal import Decimal

import pytest

from apps.materials.models import MaterialCategory, MaterialSubtype
from apps.transactions.models import Transaction
from apps.transactions.services import summarize_transaction_ledger

pytestmark = pytest.mark.django_db


def test_ledger_summary_computes_spread_and_margin():
    cat = MaterialCategory.objects.create(code="metals", name="Metals")
    sub = MaterialSubtype.objects.create(category=cat, code="copper", name="Copper")
    Transaction.objects.create(
        tx_type="purchase", subtype=sub, weight_kg=Decimal("100"), unit_price_per_kg=Decimal("6.00"), total_amount=Decimal("600.00")
    )
    Transaction.objects.create(
        tx_type="sale", subtype=sub, weight_kg=Decimal("100"), unit_price_per_kg=Decimal("7.50"), total_amount=Decimal("750.00")
    )
    summary = summarize_transaction_ledger()
    assert summary["sales_revenue"] == 750.0
    assert summary["purchase_spend"] == 600.0
    assert summary["net_spread"] == 150.0
    assert summary["margin_pct"] == 20.0
