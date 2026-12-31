"""Commercial ledger summary helpers for purchases, sales, and spread."""

from __future__ import annotations

from django.db.models import Sum

from apps.transactions.models import Transaction


def summarize_transaction_ledger(qs=None) -> dict[str, float]:
    queryset = qs if qs is not None else Transaction.objects.filter(status="completed")
    sales = float(queryset.filter(tx_type="sale").aggregate(t=Sum("total_amount"))["t"] or 0.0)
    purchases = float(queryset.filter(tx_type="purchase").aggregate(t=Sum("total_amount"))["t"] or 0.0)
    sales_kg = float(queryset.filter(tx_type="sale").aggregate(t=Sum("weight_kg"))["t"] or 0.0)
    purchases_kg = float(queryset.filter(tx_type="purchase").aggregate(t=Sum("weight_kg"))["t"] or 0.0)
    margin = sales - purchases
    margin_pct = (margin / sales * 100.0) if sales > 0 else 0.0
    return {
        "sales_revenue": round(sales, 2),
        "purchase_spend": round(purchases, 2),
        "net_spread": round(margin, 2),
        "margin_pct": round(margin_pct, 2),
        "sales_weight_kg": round(sales_kg, 2),
        "purchase_weight_kg": round(purchases_kg, 2),
    }
