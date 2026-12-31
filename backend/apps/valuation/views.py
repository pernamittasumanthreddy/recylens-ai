"""End-to-end RecycLens AI analysis, classification correction, and valuation history views."""

from __future__ import annotations

import time
from decimal import Decimal

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.classification.models import PredictionFeedback
from apps.core.permissions import ADMIN_AND_MANAGER_ROLES, IsInspectorOrAbove, user_has_role
from apps.materials.models import MaterialCategory, MaterialRate, MaterialSubtype
from apps.materials.views import validate_and_store_uploaded_image
from apps.notifications.models import Notification
from apps.quality.models import MaterialQuality
from apps.recommendations.models import RecoveryRecommendation
from apps.recommendations.services import generate_recovery_recommendation
from apps.valuation.models import MaterialAssessment, MaterialQuantity, ValuationPrediction
from apps.valuation.serializers import (
    CorrectClassificationSerializer,
    MaterialAssessmentDetailSerializer,
    MaterialAssessmentListSerializer,
)
from ml_engine.classification.predict import predict_material
from ml_engine.classification.preprocessing import preprocess_image
from ml_engine.quality.quality_assessment import UserQualityInputs, assess_material_quality
from ml_engine.regression.predict import convert_to_kg, predict_recovery_value


def _to_bool(val, default: bool = False) -> bool:
    if isinstance(val, bool):
        return val
    if val is None:
        return default
    return str(val).strip().lower() in ("true", "1", "yes", "on")


def _to_float(val, default: float = 0.0) -> float:
    try:
        return float(val)
    except (TypeError, ValueError):
        return default


class AnalyzeMaterialView(APIView):
    """Execute the full local AI pipeline:

    Upload -> Preprocess -> CNN Classification -> Quality Assessment ->
    Regression Prediction -> Recovery Recommendation -> Persist Assessment.
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @transaction.atomic
    def post(self, request):
        overall_start = time.perf_counter()
        pipeline_trace: list[dict] = []

        uploaded = request.FILES.get("image")
        if not uploaded:
            return Response(
                {"detail": "Please upload a recyclable material image (JPG, JPEG, PNG, or WEBP)."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Stage 1: Validate & store image securely on local disk
        t0 = time.perf_counter()
        try:
            image_obj = validate_and_store_uploaded_image(uploaded, request.user)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        pipeline_trace.append(
            {"stage": "image_uploaded", "label": "Image Uploaded & Validated", "duration_ms": round((time.perf_counter() - t0) * 1000, 1), "status": "completed"}
        )

        # Stage 2: OpenCV Preprocessing
        t0 = time.perf_counter()
        try:
            preprocessed = preprocess_image(image_obj.image.path)
            image_obj.preprocessing_meta = preprocessed.metadata
            image_obj.save(update_fields=["preprocessing_meta"])
        except Exception as exc:
            return Response({"detail": f"Image preprocessing failed: {exc}"}, status=status.HTTP_400_BAD_REQUEST)
        pipeline_trace.append(
            {"stage": "preprocessing", "label": "OpenCV Preprocessing & Lighting Normalization", "duration_ms": round((time.perf_counter() - t0) * 1000, 1), "status": "completed"}
        )

        # Stage 3: Local CNN Hybrid Classification
        t0 = time.perf_counter()
        cls_result = predict_material(image_obj.image.path, preprocessed=preprocessed)
        pipeline_trace.append(
            {
                "stage": "cnn_classification",
                "label": "CNN + Descriptor Classification",
                "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                "status": "completed" if cls_result["status"] == "success" else "warning",
                "detail": cls_result.get("display_name"),
            }
        )

        # Allow optional user override when submitting a known material or correcting low confidence
        manual_cat = (request.data.get("override_category") or "").strip().lower()
        manual_sub = (request.data.get("override_subtype") or "").strip().lower()

        resolved_cat_code = manual_cat or cls_result.get("predicted_category") or "other_recyclables"
        category_obj = MaterialCategory.objects.filter(code=resolved_cat_code).first()
        if not category_obj:
            category_obj = MaterialCategory.objects.first()

        resolved_sub_code = manual_sub or cls_result.get("suggested_subtype")
        subtype_obj = (
            MaterialSubtype.objects.filter(code=resolved_sub_code, category=category_obj).first()
            or MaterialSubtype.objects.filter(code=resolved_sub_code).first()
            or MaterialSubtype.objects.filter(category=category_obj).first()
        )
        if not subtype_obj:
            return Response(
                {"detail": "Material catalog is empty. Seed database material categories first."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )
        # Ensure category matches subtype consistently
        category_obj = subtype_obj.category

        # Stage 4: Quality Assessment
        t0 = time.perf_counter()
        contamination_pct = max(0.0, min(100.0, _to_float(request.data.get("contamination_pct"), 8.0)))
        moisture_level = max(0.0, min(100.0, _to_float(request.data.get("moisture_level"), 5.0)))
        user_q = UserQualityInputs(
            contamination_pct=contamination_pct,
            dirt_dust_level=max(0.0, min(100.0, _to_float(request.data.get("dirt_dust_level"), 10.0))),
            moisture_level=moisture_level,
            damage_level=max(0.0, min(100.0, _to_float(request.data.get("damage_level"), 10.0))),
            estimated_purity_pct=max(0.0, min(100.0, _to_float(request.data.get("estimated_purity_pct"), 88.0))),
            mixed_materials_detected=_to_bool(request.data.get("mixed_materials_detected"), False),
            reusable_condition=_to_bool(request.data.get("reusable_condition"), False),
            surface_condition=str(request.data.get("surface_condition") or "good").lower(),
            measured_physically=_to_bool(request.data.get("measured_physically"), False),
            inspector_notes=str(request.data.get("inspector_notes") or ""),
        )
        q_result = assess_material_quality(
            preprocessed=preprocessed, user_inputs=user_q, category=category_obj.code
        )
        quality_obj = MaterialQuality.objects.create(
            overall_score=Decimal(str(q_result["overall_score"])),
            quality_grade=q_result["quality_grade"],
            rate_multiplier=Decimal(str(q_result["rate_multiplier"])),
            estimated_recoverable_pct=Decimal(str(q_result["estimated_recoverable_pct"])),
            contamination_pct=Decimal(str(user_q.contamination_pct)),
            dirt_dust_level=Decimal(str(user_q.dirt_dust_level)),
            moisture_level=Decimal(str(user_q.moisture_level)),
            damage_level=Decimal(str(user_q.damage_level)),
            estimated_purity_pct=Decimal(str(user_q.estimated_purity_pct)),
            mixed_materials_detected=user_q.mixed_materials_detected,
            reusable_condition=user_q.reusable_condition,
            surface_condition=user_q.surface_condition if user_q.surface_condition in dict(MaterialQuality.SURFACE_CONDITIONS) else "good",
            measured_physically=user_q.measured_physically,
            inspector_notes=user_q.inspector_notes,
            visual_indicators=q_result["visual_indicators"] or {},
            factor_breakdown=q_result["factor_breakdown"],
            data_provenance_notice=q_result["data_provenance_notice"],
        )
        pipeline_trace.append(
            {
                "stage": "quality_assessment",
                "label": "Quality & Contamination Assessment",
                "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                "status": "completed",
                "detail": f"{q_result['quality_grade'].title()} ({q_result['overall_score']}/100)",
            }
        )

        # Stage 5: Quantity conversion & validation
        entered_value = max(0.001, _to_float(request.data.get("weight_value"), 10.0))
        entered_unit = str(request.data.get("weight_unit") or "kg").strip().lower()
        if entered_unit not in ("g", "kg", "t", "tonne", "tonnes", "metric_tonne"):
            entered_unit = "kg"
        stored_unit = "t" if entered_unit in ("t", "tonne", "tonnes", "metric_tonne") else entered_unit
        gross_weight_kg = convert_to_kg(entered_value, entered_unit)
        packaging_kg = max(0.0, _to_float(request.data.get("packaging_weight_kg"), 0.0))
        if packaging_kg >= gross_weight_kg:
            return Response(
                {"detail": "Packaging weight must be strictly less than gross material weight."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        net_weight_kg = round(gross_weight_kg - packaging_kg, 4)
        item_count = max(1, int(_to_float(request.data.get("item_count"), 1)))

        quantity_obj = MaterialQuantity.objects.create(
            entered_value=Decimal(str(round(entered_value, 4))),
            entered_unit=stored_unit,
            gross_weight_kg=Decimal(str(gross_weight_kg)),
            packaging_weight_kg=Decimal(str(round(packaging_kg, 4))),
            net_weight_kg=Decimal(str(net_weight_kg)),
            item_count=item_count,
            dimensions_text=str(request.data.get("dimensions_text") or "")[:120],
            contamination_pct=Decimal(str(contamination_pct)),
        )

        # Stage 6: Regression-based Recovery Value Prediction
        t0 = time.perf_counter()
        rate_obj = MaterialRate.objects.filter(subtype=subtype_obj).first()
        admin_rate = float(rate_obj.rate_per_kg) if rate_obj else None
        proc_cost_kg = (
            float(rate_obj.processing_cost_per_kg)
            if rate_obj
            else float(category_obj.default_processing_cost_per_kg)
        )
        rate_currency = rate_obj.currency if rate_obj else "USD"
        rate_source = rate_obj.source_label if rate_obj else "Default Reference Baseline Rate"

        val_result = predict_recovery_value(
            category=category_obj.code,
            subtype=subtype_obj.code,
            net_weight_kg=net_weight_kg,
            quality_score=q_result["overall_score"],
            contamination_pct=contamination_pct,
            recoverable_pct=q_result["estimated_recoverable_pct"],
            admin_rate_per_kg=admin_rate,
            processing_cost_per_kg=proc_cost_kg,
            rate_multiplier=q_result["rate_multiplier"],
            rate_source=rate_source,
        )
        valuation_obj = ValuationPrediction.objects.create(
            prediction_source=val_result["prediction_source"],
            model_version=val_result["model_version"] or "",
            model_algorithm=val_result["model_algorithm"],
            is_development_model=val_result["is_development_model"],
            rate_source=val_result["rate_source"],
            currency=rate_currency,
            base_material_rate_per_kg=Decimal(str(val_result["base_material_rate_per_kg"])),
            quality_multiplier=Decimal(str(val_result["quality_multiplier"])),
            quality_adjusted_rate_per_kg=Decimal(str(val_result["quality_adjusted_rate_per_kg"])),
            processing_cost_per_kg=Decimal(str(val_result["processing_cost_per_kg"])),
            recovery_efficiency=Decimal(str(val_result["recovery_efficiency"])),
            recoverable_pct=Decimal(str(val_result["recoverable_pct"])),
            recoverable_weight_kg=Decimal(str(val_result["recoverable_weight_kg"])),
            material_loss_kg=Decimal(str(val_result["material_loss_kg"])),
            gross_material_value=Decimal(str(val_result["gross_material_value"])),
            processing_cost=Decimal(str(val_result["processing_cost"])),
            formula_net_value=Decimal(str(val_result["formula_net_value"])),
            estimated_net_recovery_value=Decimal(str(val_result["estimated_net_recovery_value"])),
            confidence_range_low=Decimal(str(val_result["confidence_range_low"])),
            confidence_range_high=Decimal(str(val_result["confidence_range_high"])),
            formula_breakdown=val_result["formula_breakdown"],
            disclaimer=val_result["disclaimer"],
        )
        pipeline_trace.append(
            {
                "stage": "regression_prediction",
                "label": "Regression Recovery Valuation",
                "duration_ms": round((time.perf_counter() - t0) * 1000, 1),
                "status": "completed",
                "detail": f"{rate_currency} {val_result['estimated_net_recovery_value']:.2f}",
            }
        )

        # Stage 7: Recovery Recommendation
        rec_result = generate_recovery_recommendation(
            category=category_obj.code,
            subtype=subtype_obj.code,
            quality_score=q_result["overall_score"],
            quality_grade=q_result["quality_grade"],
            contamination_pct=contamination_pct,
            recoverable_pct=q_result["estimated_recoverable_pct"],
            mixed_materials=user_q.mixed_materials_detected,
            reusable_condition=user_q.reusable_condition,
            moisture_level=moisture_level,
        )
        rec_obj = RecoveryRecommendation.objects.create(**rec_result)

        total_ms = int(round((time.perf_counter() - overall_start) * 1000))
        pipeline_trace.append(
            {"stage": "final_valuation", "label": "Final Valuation Saved", "duration_ms": total_ms, "status": "completed"}
        )

        manual_override_used = bool(manual_cat or manual_sub)
        assessment = MaterialAssessment.objects.create(
            user=request.user,
            organization=request.user.organization,
            recycling_center=request.user.recycling_center,
            image=image_obj,
            category=category_obj,
            subtype=subtype_obj,
            quality=quality_obj,
            quantity=quantity_obj,
            valuation=valuation_obj,
            recommendation=rec_obj,
            status="corrected" if manual_override_used else "completed",
            predicted_category_code=cls_result.get("predicted_category") or category_obj.code,
            predicted_subtype_code=cls_result.get("suggested_subtype") or subtype_obj.code,
            classification_confidence=float(cls_result.get("confidence", 0.0)),
            confidence_band=cls_result.get("confidence_band", "none"),
            class_probabilities=cls_result.get("probabilities", {}),
            component_predictions=cls_result.get("component_predictions", {}),
            classifier_model_version=cls_result.get("model_version") or "",
            classifier_is_dev_model=bool(cls_result.get("is_development_model", True)),
            uncertainty_warning=bool(cls_result.get("uncertainty_warning", False)),
            uncertainty_message=cls_result.get("uncertainty_message", ""),
            was_manually_corrected=manual_override_used,
            pipeline_trace=pipeline_trace,
            total_processing_ms=total_ms,
            title=str(request.data.get("title") or f"{subtype_obj.name} — {net_weight_kg:g} kg")[:180],
            notes=str(request.data.get("notes") or ""),
        )

        # Notifications & Audit Log
        if val_result["estimated_net_recovery_value"] >= 250.0:
            Notification.objects.create(
                recipient=request.user,
                title="High-Value Material Discovery",
                message=f"{assessment.reference_code} ({subtype_obj.name}) estimated at {rate_currency} {val_result['estimated_net_recovery_value']:.2f}.",
                level="success",
                category="valuation",
                link=f"/assessments/{assessment.id}",
            )
        elif cls_result.get("confidence_band") == "low":
            Notification.objects.create(
                recipient=request.user,
                title="Low Classification Confidence",
                message=f"Review {assessment.reference_code}: CNN confidence was {cls_result.get('confidence', 0)*100:.1f}%.",
                level="warning",
                category="classification",
                link=f"/assessments/{assessment.id}",
            )

        log_audit_event(
            user=request.user,
            action="assessment.analyze",
            resource_type="MaterialAssessment",
            resource_id=str(assessment.id),
            description=f"Analyzed {assessment.reference_code} ({subtype_obj.code}, {net_weight_kg} kg) -> {rate_currency} {val_result['estimated_net_recovery_value']:.2f}.",
            request=request,
        )

        serializer = MaterialAssessmentDetailSerializer(assessment, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class MaterialAssessmentViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    filterset_fields = ["category__code", "subtype__code", "quality__quality_grade", "status", "was_manually_corrected"]
    search_fields = ["reference_code", "title", "subtype__name", "category__name", "notes"]
    ordering_fields = ["created_at", "valuation__estimated_net_recovery_value", "quality__overall_score", "quantity__net_weight_kg"]

    def get_queryset(self):
        qs = MaterialAssessment.objects.select_related(
            "user",
            "organization",
            "recycling_center",
            "image",
            "category",
            "subtype",
            "quality",
            "quantity",
            "valuation",
            "recommendation",
        )
        if user_has_role(self.request.user, ADMIN_AND_MANAGER_ROLES | {"material_inspector"}):
            return qs
        return qs.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == "list":
            return MaterialAssessmentListSerializer
        return MaterialAssessmentDetailSerializer

    def perform_destroy(self, instance):
        instance.soft_delete()
        log_audit_event(
            user=self.request.user,
            action="assessment.delete",
            resource_type="MaterialAssessment",
            resource_id=str(instance.id),
            description=f"Soft-deleted assessment {instance.reference_code}.",
            request=self.request,
        )

    @action(detail=True, methods=["post"], permission_classes=[IsInspectorOrAbove])
    @transaction.atomic
    def correct_classification(self, request, pk=None):
        """Allow authorized inspector/manager/admin to correct prediction and recalculate value."""
        assessment = self.get_object()
        ser = CorrectClassificationSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        new_cat = MaterialCategory.objects.filter(code=ser.validated_data["category_code"]).first()
        new_sub = MaterialSubtype.objects.filter(code=ser.validated_data["subtype_code"]).first()
        if not new_cat or not new_sub:
            return Response({"detail": "Invalid material category or subtype code."}, status=400)

        PredictionFeedback.objects.create(
            assessment=assessment,
            submitted_by=request.user,
            predicted_category=assessment.predicted_category_code,
            predicted_confidence=assessment.classification_confidence,
            corrected_category=new_cat.code,
            corrected_subtype=new_sub.code,
            model_version=assessment.classifier_model_version,
            comment=ser.validated_data.get("comment", ""),
        )

        # Recalculate valuation with the corrected material rate
        rate_obj = MaterialRate.objects.filter(subtype=new_sub).first()
        val_result = predict_recovery_value(
            category=new_cat.code,
            subtype=new_sub.code,
            net_weight_kg=float(assessment.quantity.net_weight_kg),
            quality_score=float(assessment.quality.overall_score),
            contamination_pct=float(assessment.quality.contamination_pct),
            recoverable_pct=float(assessment.quality.estimated_recoverable_pct),
            admin_rate_per_kg=float(rate_obj.rate_per_kg) if rate_obj else None,
            processing_cost_per_kg=float(rate_obj.processing_cost_per_kg) if rate_obj else float(new_cat.default_processing_cost_per_kg),
            rate_multiplier=float(assessment.quality.rate_multiplier),
            rate_source=rate_obj.source_label if rate_obj else "Default Baseline Rate",
        )
        v = assessment.valuation
        v.base_material_rate_per_kg = Decimal(str(val_result["base_material_rate_per_kg"]))
        v.quality_adjusted_rate_per_kg = Decimal(str(val_result["quality_adjusted_rate_per_kg"]))
        v.processing_cost_per_kg = Decimal(str(val_result["processing_cost_per_kg"]))
        v.gross_material_value = Decimal(str(val_result["gross_material_value"]))
        v.processing_cost = Decimal(str(val_result["processing_cost"]))
        v.formula_net_value = Decimal(str(val_result["formula_net_value"]))
        v.estimated_net_recovery_value = Decimal(str(val_result["estimated_net_recovery_value"]))
        v.confidence_range_low = Decimal(str(val_result["confidence_range_low"]))
        v.confidence_range_high = Decimal(str(val_result["confidence_range_high"]))
        v.formula_breakdown = val_result["formula_breakdown"]
        v.save()

        # Refresh recommendation
        rec_result = generate_recovery_recommendation(
            category=new_cat.code,
            subtype=new_sub.code,
            quality_score=float(assessment.quality.overall_score),
            quality_grade=assessment.quality.quality_grade,
            contamination_pct=float(assessment.quality.contamination_pct),
            recoverable_pct=float(assessment.quality.estimated_recoverable_pct),
            mixed_materials=assessment.quality.mixed_materials_detected,
            reusable_condition=assessment.quality.reusable_condition,
            moisture_level=float(assessment.quality.moisture_level),
        )
        for field, value in rec_result.items():
            setattr(assessment.recommendation, field, value)
        assessment.recommendation.save()

        assessment.category = new_cat
        assessment.subtype = new_sub
        assessment.was_manually_corrected = True
        assessment.status = "corrected"
        assessment.save(update_fields=["category", "subtype", "was_manually_corrected", "status", "updated_at"])

        log_audit_event(
            user=request.user,
            action="assessment.corrected",
            resource_type="MaterialAssessment",
            resource_id=str(assessment.id),
            description=f"Manually corrected {assessment.reference_code} to {new_cat.code}/{new_sub.code}.",
            request=request,
        )

        return Response(MaterialAssessmentDetailSerializer(assessment, context={"request": request}).data)
