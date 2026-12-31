from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated

from apps.audit.services import log_audit_event
from apps.inventory.models import InventoryItem, MaterialBatch


class MaterialBatchSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    center_name = serializers.CharField(source="recycling_center.name", read_only=True)
    assessment_count = serializers.IntegerField(source="assessments.count", read_only=True)

    class Meta:
        model = MaterialBatch
        fields = [
            "id",
            "batch_code",
            "recycling_center",
            "center_name",
            "category",
            "category_name",
            "subtype",
            "subtype_name",
            "total_weight_kg",
            "average_quality_score",
            "estimated_value",
            "currency",
            "status",
            "storage_bay",
            "notes",
            "assessment_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "batch_code", "created_at", "updated_at"]


class InventoryItemSerializer(serializers.ModelSerializer):
    center_name = serializers.CharField(source="recycling_center.name", read_only=True)
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    subtype_code = serializers.CharField(source="subtype.code", read_only=True)
    category_name = serializers.CharField(source="subtype.category.name", read_only=True)
    category_code = serializers.CharField(source="subtype.category.code", read_only=True)
    available_kg = serializers.FloatField(read_only=True)
    estimated_total_value = serializers.SerializerMethodField()

    class Meta:
        model = InventoryItem
        fields = [
            "id",
            "recycling_center",
            "center_name",
            "subtype",
            "subtype_code",
            "subtype_name",
            "category_code",
            "category_name",
            "quantity_kg",
            "reserved_kg",
            "available_kg",
            "reorder_threshold_kg",
            "storage_location",
            "last_quality_grade",
            "estimated_unit_value",
            "estimated_total_value",
            "updated_at",
        ]

    def get_estimated_total_value(self, obj):
        return round(float(obj.quantity_kg) * float(obj.estimated_unit_value), 2)


class MaterialBatchViewSet(viewsets.ModelViewSet):
    queryset = MaterialBatch.objects.select_related("recycling_center", "category", "subtype").all()
    serializer_class = MaterialBatchSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["status", "category__code", "recycling_center"]
    search_fields = ["batch_code", "subtype__name", "storage_bay"]

    def perform_create(self, serializer):
        batch = serializer.save(created_by=self.request.user)
        log_audit_event(
            user=self.request.user,
            action="batch.create",
            resource_type="MaterialBatch",
            resource_id=str(batch.id),
            description=f"Created batch {batch.batch_code} ({batch.total_weight_kg} kg).",
            request=self.request,
        )


class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.select_related(
        "recycling_center", "subtype", "subtype__category"
    ).all()
    serializer_class = InventoryItemSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["recycling_center", "subtype__category__code", "last_quality_grade"]
    search_fields = ["subtype__name", "storage_location", "recycling_center__name"]
