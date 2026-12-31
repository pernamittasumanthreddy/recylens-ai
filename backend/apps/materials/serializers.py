from rest_framework import serializers

from apps.materials.models import (
    MaterialCategory,
    MaterialImage,
    MaterialRate,
    MaterialRateHistory,
    MaterialSubtype,
)


class MaterialSubtypeSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source="category.code", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    current_rate_per_kg = serializers.DecimalField(
        source="current_rate.rate_per_kg", max_digits=10, decimal_places=4, read_only=True, default=None
    )
    processing_cost_per_kg = serializers.DecimalField(
        source="current_rate.processing_cost_per_kg", max_digits=10, decimal_places=4, read_only=True, default=None
    )

    class Meta:
        model = MaterialSubtype
        fields = [
            "id",
            "category",
            "category_code",
            "category_name",
            "code",
            "name",
            "resin_or_grade_code",
            "description",
            "typical_recovery_rate_pct",
            "environmental_co2_saved_per_kg",
            "current_rate_per_kg",
            "processing_cost_per_kg",
        ]


class MaterialCategorySerializer(serializers.ModelSerializer):
    subtypes = MaterialSubtypeSerializer(many=True, read_only=True)
    subtype_count = serializers.IntegerField(source="subtypes.count", read_only=True)

    class Meta:
        model = MaterialCategory
        fields = [
            "id",
            "code",
            "name",
            "description",
            "default_processing_cost_per_kg",
            "color_hex",
            "icon_name",
            "handling_guidelines",
            "is_hazardous",
            "sort_order",
            "subtype_count",
            "subtypes",
        ]


class MaterialRateSerializer(serializers.ModelSerializer):
    subtype_code = serializers.CharField(source="subtype.code", read_only=True)
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    category_code = serializers.CharField(source="subtype.category.code", read_only=True)
    category_name = serializers.CharField(source="subtype.category.name", read_only=True)
    updated_by_name = serializers.CharField(source="updated_by.full_name", read_only=True, default=None)
    reason = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = MaterialRate
        fields = [
            "id",
            "subtype",
            "subtype_code",
            "subtype_name",
            "category_code",
            "category_name",
            "rate_per_kg",
            "processing_cost_per_kg",
            "currency",
            "source_label",
            "notes",
            "updated_by",
            "updated_by_name",
            "updated_at",
            "reason",
        ]
        read_only_fields = ["id", "updated_by", "updated_at"]


class MaterialRateHistorySerializer(serializers.ModelSerializer):
    subtype_code = serializers.CharField(source="subtype.code", read_only=True)
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    changed_by_name = serializers.CharField(source="changed_by.full_name", read_only=True, default="System")

    class Meta:
        model = MaterialRateHistory
        fields = [
            "id",
            "subtype",
            "subtype_code",
            "subtype_name",
            "previous_rate_per_kg",
            "new_rate_per_kg",
            "processing_cost_per_kg",
            "currency",
            "reason",
            "changed_by_name",
            "created_at",
        ]


class MaterialImageSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()

    class Meta:
        model = MaterialImage
        fields = [
            "id",
            "url",
            "original_filename",
            "file_size_bytes",
            "width",
            "height",
            "mime_type",
            "sha256_hash",
            "preprocessing_meta",
            "created_at",
        ]

    def get_url(self, obj):
        request = self.context.get("request")
        if not obj.image:
            return None
        if request is not None:
            return request.build_absolute_uri(obj.image.url)
        return obj.image.url
