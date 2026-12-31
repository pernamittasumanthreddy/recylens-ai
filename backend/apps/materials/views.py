"""Material categories, subtypes, local rates, rate history, and validated image uploads."""

from __future__ import annotations

import os

from django.conf import settings
from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.audit.services import log_audit_event
from apps.core.permissions import IsSuperAdmin, IsSuperAdminOrReadOnly
from apps.materials.models import (
    MaterialCategory,
    MaterialImage,
    MaterialRate,
    MaterialRateHistory,
    MaterialSubtype,
)
from apps.materials.serializers import (
    MaterialCategorySerializer,
    MaterialImageSerializer,
    MaterialRateHistorySerializer,
    MaterialRateSerializer,
    MaterialSubtypeSerializer,
)
from ml_engine.utils.registry import sha256_bytes


def validate_and_store_uploaded_image(uploaded_file, user) -> MaterialImage:
    """Strictly validate extension, size, and readable image bytes before persisting locally."""
    ext = os.path.splitext(uploaded_file.name)[1].lower().lstrip(".")
    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError(
            f"Unsupported image format '.{ext}'. Allowed: {', '.join(settings.ALLOWED_IMAGE_EXTENSIONS)}"
        )
    if uploaded_file.size <= 0:
        raise ValueError("Uploaded image file is empty.")
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE_BYTES:
        raise ValueError(f"Image exceeds maximum allowed size of {settings.MAX_UPLOAD_SIZE_MB} MB.")

    raw = uploaded_file.read()
    uploaded_file.seek(0)
    digest = sha256_bytes(raw)

    from io import BytesIO
    from PIL import Image

    try:
        with Image.open(BytesIO(raw)) as img:
            img.verify()
        with Image.open(BytesIO(raw)) as img:
            width, height = img.size
            mime = Image.MIME.get(img.format, uploaded_file.content_type or "image/jpeg")
    except Exception as exc:
        raise ValueError(f"Invalid or corrupted image file: {exc}") from exc

    return MaterialImage.objects.create(
        uploaded_by=user if getattr(user, "is_authenticated", False) else None,
        image=uploaded_file,
        original_filename=os.path.basename(uploaded_file.name)[:255],
        file_size_bytes=len(raw),
        width=width,
        height=height,
        mime_type=mime,
        sha256_hash=digest,
    )


class MaterialCategoryViewSet(viewsets.ModelViewSet):
    queryset = MaterialCategory.objects.prefetch_related("subtypes__current_rate").all()
    serializer_class = MaterialCategorySerializer
    pagination_class = None

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsSuperAdmin()]


class MaterialSubtypeViewSet(viewsets.ModelViewSet):
    queryset = MaterialSubtype.objects.select_related("category", "current_rate").all()
    serializer_class = MaterialSubtypeSerializer
    permission_classes = [IsSuperAdminOrReadOnly]
    filterset_fields = ["category__code", "category"]
    search_fields = ["name", "code", "resin_or_grade_code"]
    pagination_class = None


class MaterialRateViewSet(viewsets.ModelViewSet):
    queryset = MaterialRate.objects.select_related(
        "subtype", "subtype__category", "updated_by"
    ).all()
    serializer_class = MaterialRateSerializer
    permission_classes = [IsSuperAdminOrReadOnly]
    filterset_fields = ["subtype__category__code", "subtype__code", "currency"]
    search_fields = ["subtype__name", "subtype__code", "source_label"]
    pagination_class = None

    @transaction.atomic
    def perform_update(self, serializer):
        instance = self.get_object()
        prev_rate = instance.rate_per_kg
        reason = serializer.validated_data.pop("reason", "Manual administrator update")
        updated = serializer.save(updated_by=self.request.user)
        MaterialRateHistory.objects.create(
            subtype=updated.subtype,
            previous_rate_per_kg=prev_rate,
            new_rate_per_kg=updated.rate_per_kg,
            processing_cost_per_kg=updated.processing_cost_per_kg,
            currency=updated.currency,
            reason=reason or "Manual administrator update",
            changed_by=self.request.user,
        )
        log_audit_event(
            user=self.request.user,
            action="material_rate.update",
            resource_type="MaterialRate",
            resource_id=str(updated.id),
            description=f"Updated {updated.subtype.code} rate from {prev_rate} to {updated.rate_per_kg} {updated.currency}/kg.",
            metadata={"previous": str(prev_rate), "new": str(updated.rate_per_kg), "reason": reason},
            request=self.request,
        )

    @action(detail=True, methods=["get"])
    def history(self, request, pk=None):
        rate = self.get_object()
        qs = MaterialRateHistory.objects.filter(subtype=rate.subtype).select_related("changed_by")[:50]
        return Response(MaterialRateHistorySerializer(qs, many=True).data)


class MaterialRateHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MaterialRateHistory.objects.select_related("subtype", "changed_by").all()
    serializer_class = MaterialRateHistorySerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["subtype__code", "subtype"]


class MaterialImageViewSet(viewsets.ModelViewSet):
    queryset = MaterialImage.objects.all()
    serializer_class = MaterialImageSerializer
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def create(self, request, *args, **kwargs):
        uploaded = request.FILES.get("image")
        if not uploaded:
            return Response({"detail": "No image file provided under key 'image'."}, status=400)
        try:
            obj = validate_and_store_uploaded_image(uploaded, request.user)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        serializer = self.get_serializer(obj, context={"request": request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)
