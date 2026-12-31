"""Real database-driven analytics endpoints for dashboard and insights."""

from __future__ import annotations

from datetime import timedelta

from django.db.models import Avg, Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.permissions import ADMIN_AND_MANAGER_ROLES, user_has_role
from apps.inventory.models import InventoryItem
from apps.materials.models import MaterialCategory
from apps.transactions.models import Transaction
from apps.valuation.models import MaterialAssessment
from apps.valuation.serializers import MaterialAssessmentListSerializer
from ml_engine.utils.registry import get_active_model_entry


class DashboardOverviewView(APIView):
    """Returns live database KPIs, distributions, trends, and high-value discoveries."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = MaterialAssessment.objects.select_related(
            "category", "subtype", "quality", "quantity", "valuation", "recommendation", "image", "user"
        )
        if not user_has_role(request.user, ADMIN_AND_MANAGER_ROLES | {"material_inspector"}):
            qs = qs.filter(user=request.user)

        totals = qs.aggregate(
            total_assessments=Count("id"),
            total_value=Sum("valuation__estimated_net_recovery_value"),
            total_gross=Sum("valuation__gross_material_value"),
            total_weight_kg=Sum("quantity__net_weight_kg"),
            total_recoverable_kg=Sum("valuation__recoverable_weight_kg"),
            avg_quality=Avg("quality__overall_score"),
            avg_confidence=Avg("classification_confidence"),
        )

        # Category distribution
        cat_rows = (
            qs.values("category__code", "category__name", "category__color_hex")
            .annotate(
                count=Count("id"),
                total_value=Sum("valuation__estimated_net_recovery_value"),
                total_weight_kg=Sum("quantity__net_weight_kg"),
                avg_quality=Avg("quality__overall_score"),
            )
            .order_by("-total_value")
        )
        category_distribution = [
            {
                "code": r["category__code"],
                "name": r["category__name"],
                "color": r["category__color_hex"],
                "count": r["count"],
                "total_value": round(float(r["total_value"] or 0), 2),
                "total_weight_kg": round(float(r["total_weight_kg"] or 0), 2),
                "avg_quality": round(float(r["avg_quality"] or 0), 1),
            }
            for r in cat_rows
        ]

        # Quality distribution
        quality_order = ["premium", "good", "average", "low", "rejected"]
        q_map = {
            r["quality__quality_grade"]: r["count"]
            for r in qs.values("quality__quality_grade").annotate(count=Count("id"))
        }
        quality_distribution = [
            {"grade": g, "label": g.title(), "count": q_map.get(g, 0)} for g in quality_order
        ]

        # Recovery method breakdown
        rec_rows = (
            qs.values("recommendation__method", "recommendation__method_label")
            .annotate(count=Count("id"), total_value=Sum("valuation__estimated_net_recovery_value"))
            .order_by("-count")
        )
        recovery_breakdown = [
            {
                "method": r["recommendation__method"],
                "label": r["recommendation__method_label"],
                "count": r["count"],
                "total_value": round(float(r["total_value"] or 0), 2),
            }
            for r in rec_rows
        ]

        # Time-series trend (last 30 days)
        since = timezone.now() - timedelta(days=30)
        trend_rows = (
            qs.filter(created_at__gte=since)
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(
                value=Sum("valuation__estimated_net_recovery_value"),
                weight_kg=Sum("quantity__net_weight_kg"),
                count=Count("id"),
            )
            .order_by("day")
        )
        value_trends = [
            {
                "date": str(r["day"]),
                "value": round(float(r["value"] or 0), 2),
                "weight_kg": round(float(r["weight_kg"] or 0), 2),
                "count": r["count"],
            }
            for r in trend_rows
        ]

        recent = MaterialAssessmentListSerializer(qs[:6], many=True, context={"request": request}).data
        high_value = MaterialAssessmentListSerializer(
            qs.order_by("-valuation__estimated_net_recovery_value")[:5],
            many=True,
            context={"request": request},
        ).data

        # Estimated CO2e saved (illustrative from DB subtype factors)
        co2_saved = 0.0
        for a in qs.select_related("subtype", "valuation")[:500]:
            co2_saved += float(a.valuation.recoverable_weight_kg) * float(a.subtype.environmental_co2_saved_per_kg)

        # Inventory & Transaction summaries
        inv_agg = InventoryItem.objects.aggregate(total_stock_kg=Sum("quantity_kg"))
        tx_sales = Transaction.objects.filter(tx_type="sale", status="completed").aggregate(
            total=Sum("total_amount")
        )
        tx_purchases = Transaction.objects.filter(tx_type="purchase", status="completed").aggregate(
            total=Sum("total_amount")
        )

        cls_entry = get_active_model_entry("classification")
        reg_entry = get_active_model_entry("regression")

        return Response(
            {
                "kpis": {
                    "total_assessments": totals["total_assessments"] or 0,
                    "total_estimated_value": round(float(totals["total_value"] or 0), 2),
                    "total_gross_value": round(float(totals["total_gross"] or 0), 2),
                    "total_weight_kg": round(float(totals["total_weight_kg"] or 0), 2),
                    "total_recoverable_kg": round(float(totals["total_recoverable_kg"] or 0), 2),
                    "avg_quality_score": round(float(totals["avg_quality"] or 0), 1),
                    "avg_classification_confidence": round(float(totals["avg_confidence"] or 0) * 100, 1),
                    "estimated_co2e_saved_kg": round(co2_saved, 1),
                    "inventory_stock_kg": round(float(inv_agg["total_stock_kg"] or 0), 2),
                    "total_sales_revenue": round(float(tx_sales["total"] or 0), 2),
                    "total_purchase_spend": round(float(tx_purchases["total"] or 0), 2),
                },
                "category_distribution": category_distribution,
                "quality_distribution": quality_distribution,
                "recovery_breakdown": recovery_breakdown,
                "value_trends": value_trends,
                "recent_activity": recent,
                "high_value_discoveries": high_value,
                "model_summary": {
                    "classification_active": bool(cls_entry),
                    "classification_version": cls_entry.get("version") if cls_entry else None,
                    "classification_accuracy": cls_entry.get("metrics", {}).get("accuracy") if cls_entry else None,
                    "classification_is_dev": cls_entry.get("is_development_data") if cls_entry else None,
                    "regression_active": bool(reg_entry),
                    "regression_version": reg_entry.get("version") if reg_entry else None,
                    "regression_algorithm": reg_entry.get("algorithm") if reg_entry else None,
                    "regression_r2": reg_entry.get("metrics", {}).get("best_metrics", {}).get("r2_score")
                    if reg_entry
                    else None,
                    "regression_is_dev": reg_entry.get("is_development_data") if reg_entry else None,
                },
            }
        )


class PublicPlatformStatsView(APIView):
    """Lightweight public summary for the landing page (reads live local DB counts)."""

    permission_classes = []

    def get(self, request):
        categories_count = MaterialCategory.objects.count()
        assessments_count = MaterialAssessment.objects.count()
        totals = MaterialAssessment.objects.aggregate(
            total_value=Sum("valuation__estimated_net_recovery_value"),
            total_weight=Sum("quantity__net_weight_kg"),
        )
        cls_entry = get_active_model_entry("classification")
        reg_entry = get_active_model_entry("regression")
        return Response(
            {
                "material_categories": categories_count,
                "total_assessments": assessments_count,
                "total_estimated_value": round(float(totals["total_value"] or 0), 2),
                "total_weight_kg": round(float(totals["total_weight"] or 0), 2),
                "offline_capable": True,
                "external_apis": 0,
                "classification_ready": bool(cls_entry),
                "regression_ready": bool(reg_entry),
            }
        )
