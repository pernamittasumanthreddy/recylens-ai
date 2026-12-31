"""Serializers for MaterialAssessment and the complete end-to-end analysis workflow."""

from rest_framework import serializers

from apps.materials.serializers import MaterialImageSerializer
from apps.quality.models import MaterialQuality
from apps.recommendations.models import RecoveryRecommendation
from apps.valuation.models import MaterialAssessment, MaterialQuantity, ValuationPrediction


class MaterialQualitySerializer(serializers.ModelSerializer):
    class Meta:
        model = MaterialQuality
        fields = "__all__"


class MaterialQuantitySerializer(serializers.ModelSerializer):
    class Meta:
        model = MaterialQuantity
        fields = "__all__"


class ValuationPredictionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ValuationPrediction
        fields = "__all__"


class RecoveryRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecoveryRecommendation
        fields = "__all__"


class MaterialAssessmentListSerializer(serializers.ModelSerializer):
    category_code = serializers.CharField(source="category.code", read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    category_color = serializers.CharField(source="category.color_hex", read_only=True)
    subtype_code = serializers.CharField(source="subtype.code", read_only=True)
    subtype_name = serializers.CharField(source="subtype.name", read_only=True)
    quality_score = serializers.DecimalField(
        source="quality.overall_score", max_digits=5, decimal_places=2, read_only=True
    )
    quality_grade = serializers.CharField(source="quality.quality_grade", read_only=True)
    net_weight_kg = serializers.DecimalField(
        source="quantity.net_weight_kg", max_digits=14, decimal_places=4, read_only=True
    )
    estimated_net_value = serializers.DecimalField(
        source="valuation.estimated_net_recovery_value", max_digits=14, decimal_places=2, read_only=True
    )
    gross_value = serializers.DecimalField(
        source="valuation.gross_material_value", max_digits=14, decimal_places=2, read_only=True
    )
    currency = serializers.CharField(source="valuation.currency", read_only=True)
    recommendation_method = serializers.CharField(source="recommendation.method_label", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True, default="Anonymous")
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = MaterialAssessment
        fields = [
            "id",
            "reference_code",
            "title",
            "status",
            "category",
            "category_code",
            "category_name",
            "category_color",
            "subtype",
            "subtype_code",
            "subtype_name",
            "classification_confidence",
            "confidence_band",
            "uncertainty_warning",
            "was_manually_corrected",
            "quality_score",
            "quality_grade",
            "net_weight_kg",
            "gross_value",
            "estimated_net_value",
            "currency",
            "recommendation_method",
            "user_name",
            "image_url",
            "total_processing_ms",
            "created_at",
        ]

    def get_image_url(self, obj):
        if not obj.image or not obj.image.image:
            return None
        request = self.context.get("request")
        if request is not None:
            return request.build_absolute_uri(obj.image.image.url)
        return obj.image.image.url


class MaterialAssessmentDetailSerializer(MaterialAssessmentListSerializer):
    image = MaterialImageSerializer(read_only=True)
    quality = MaterialQualitySerializer(read_only=True)
    quantity = MaterialQuantitySerializer(read_only=True)
    valuation = ValuationPredictionSerializer(read_only=True)
    recommendation = RecoveryRecommendationSerializer(read_only=True)
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)
    recycling_center_name = serializers.CharField(
        source="recycling_center.name", read_only=True, default=None
    )

    class Meta(MaterialAssessmentListSerializer.Meta):
        fields = MaterialAssessmentListSerializer.Meta.fields + [
            "organization",
            "organization_name",
            "recycling_center",
            "recycling_center_name",
            "image",
            "quality",
            "quantity",
            "valuation",
            "recommendation",
            "predicted_category_code",
            "predicted_subtype_code",
            "class_probabilities",
            "component_predictions",
            "classifier_model_version",
            "classifier_is_dev_model",
            "uncertainty_message",
            "pipeline_trace",
            "notes",
            "updated_at",
        ]


class CorrectClassificationSerializer(serializers.Serializer):
    category_code = serializers.CharField()
    subtype_code = serializers.CharField()
    comment = serializers.CharField(required=False, allow_blank=True, default="")
