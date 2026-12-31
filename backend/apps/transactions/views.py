from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.audit.services import log_audit_event
from apps.core.permissions import IsTradingRole
from apps.transactions.models import PurchaseRecord, SalesRecord, Transaction


class TransactionSerializer(serializers.ModelSerializer):
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    category_name = serializers.CharField(source="subtype.category.name", read_only=True)
    center_name = serializers.CharField(source="recycling_center.name", read_only=True, default=None)
    dealer_name = serializers.CharField(source="scrap_dealer.business_name", read_only=True, default=None)
    recorded_by_name = serializers.CharField(source="recorded_by.full_name", read_only=True, default=None)

    class Meta:
        model = Transaction
        fields = [
            "id",
            "tx_code",
            "tx_type",
            "status",
            "subtype",
            "subtype_name",
            "category_name",
            "recycling_center",
            "center_name",
            "scrap_dealer",
            "dealer_name",
            "assessment",
            "weight_kg",
            "unit_price_per_kg",
            "total_amount",
            "currency",
            "counterparty_name",
            "notes",
            "recorded_by",
            "recorded_by_name",
            "created_at",
        ]
        read_only_fields = ["id", "tx_code", "recorded_by", "created_at"]


class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.select_related(
        "subtype", "subtype__category", "recycling_center", "scrap_dealer", "recorded_by"
    ).all()
    serializer_class = TransactionSerializer
    filterset_fields = ["tx_type", "status", "subtype__category__code", "recycling_center"]
    search_fields = ["tx_code", "counterparty_name", "subtype__name", "notes"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [IsAuthenticated()]
        return [IsTradingRole()]

    def perform_create(self, serializer):
        weight = float(serializer.validated_data.get("weight_kg", 0))
        unit_price = float(serializer.validated_data.get("unit_price_per_kg", 0))
        total = serializer.validated_data.get("total_amount") or round(weight * unit_price, 2)
        tx = serializer.save(recorded_by=self.request.user, total_amount=total)
        if tx.tx_type == "purchase":
            PurchaseRecord.objects.create(transaction=tx, supplier_name=tx.counterparty_name or "Local Supplier")
        elif tx.tx_type == "sale":
            SalesRecord.objects.create(transaction=tx, buyer_name=tx.counterparty_name or "Recycling Buyer")
        log_audit_event(
            user=self.request.user,
            action=f"transaction.{tx.tx_type}",
            resource_type="Transaction",
            resource_id=str(tx.id),
            description=f"Recorded {tx.tx_type} {tx.tx_code} ({tx.weight_kg} kg, {tx.currency} {tx.total_amount}).",
            request=self.request,
        )
