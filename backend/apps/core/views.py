"""Core health, metadata, and platform capability endpoints."""

from __future__ import annotations

from django.conf import settings
from django.db import connection
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from ml_engine.classification.model import detect_available_dl_backends
from ml_engine.utils.config import MATERIAL_CATEGORIES, UNIT_CONVERSION_TO_KG
from ml_engine.utils.registry import get_active_model_entry


class HealthCheckView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        db_ok = True
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False

        cls_model = get_active_model_entry("classification")
        reg_model = get_active_model_entry("regression")

        return Response(
            {
                "status": "healthy" if db_ok else "degraded",
                "service": "RecycLens AI Backend",
                "version": "1.0.0",
                "external_apis": False,
                "offline_capable": True,
                "database": {
                    "connected": db_ok,
                    "engine": settings.DB_ENGINE,
                },
                "ml_engine": {
                    "backends": detect_available_dl_backends(),
                    "classification_model": {
                        "active": bool(cls_model),
                        "version": cls_model.get("version") if cls_model else None,
                        "is_development_data": cls_model.get("is_development_data") if cls_model else None,
                    },
                    "regression_model": {
                        "active": bool(reg_model),
                        "version": reg_model.get("version") if reg_model else None,
                        "algorithm": reg_model.get("algorithm") if reg_model else None,
                        "is_development_data": reg_model.get("is_development_data") if reg_model else None,
                    },
                },
                "supported_image_extensions": settings.ALLOWED_IMAGE_EXTENSIONS,
                "max_upload_size_mb": settings.MAX_UPLOAD_SIZE_MB,
                "supported_categories": MATERIAL_CATEGORIES,
                "supported_units": list(UNIT_CONVERSION_TO_KG.keys()),
            }
        )
