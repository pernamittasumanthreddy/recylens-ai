"""Model registry, dataset inspection, local retraining, and feedback endpoints."""

from __future__ import annotations

from pathlib import Path

from django.conf import settings
from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.audit.services import log_audit_event
from apps.classification.models import MLModel, ModelEvaluation, PredictionFeedback, TrainingDataset
from apps.core.permissions import IsInspectorOrAbove, IsSuperAdmin
from ml_engine.classification.model import detect_available_dl_backends
from ml_engine.classification.predict import clear_classifier_cache
from ml_engine.classification.train import train_hybrid_cnn_classifier
from ml_engine.regression.predict import clear_regressor_cache
from ml_engine.regression.train import train_and_compare_regressors
from ml_engine.utils.config import DATASETS_DIR, SUPPORTED_IMAGE_EXTENSIONS
from ml_engine.utils.registry import load_registry, sha256_file
from ml_engine.utils.sample_data_generator import generate_development_image_dataset


class MLModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = MLModel
        fields = [
            "id",
            "version",
            "name",
            "task",
            "algorithm",
            "artifact_path",
            "status",
            "is_active",
            "is_development_data",
            "dataset_source",
            "metrics_json",
            "notes",
            "created_at",
            "updated_at",
        ]


class ModelEvaluationSerializer(serializers.ModelSerializer):
    model_version = serializers.CharField(source="ml_model.version", read_only=True)

    class Meta:
        model = ModelEvaluation
        fields = [
            "id",
            "ml_model",
            "model_version",
            "evaluation_name",
            "sample_count",
            "primary_metric_name",
            "primary_metric_value",
            "metrics_json",
            "confusion_matrix",
            "notes",
            "created_at",
        ]


class TrainingDatasetSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingDataset
        fields = [
            "id",
            "name",
            "description",
            "task",
            "storage_path",
            "total_items",
            "duplicate_count",
            "class_distribution",
            "split_config",
            "status",
            "is_development_data",
            "created_at",
            "updated_at",
        ]


class PredictionFeedbackSerializer(serializers.ModelSerializer):
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True, default=None)
    assessment_reference = serializers.CharField(source="assessment.reference_code", read_only=True)

    class Meta:
        model = PredictionFeedback
        fields = [
            "id",
            "assessment",
            "assessment_reference",
            "submitted_by",
            "submitted_by_name",
            "predicted_category",
            "predicted_confidence",
            "corrected_category",
            "corrected_subtype",
            "model_version",
            "comment",
            "is_reviewed",
            "created_at",
        ]
        read_only_fields = ["id", "submitted_by", "created_at"]


class ModelIntelligenceOverviewView(APIView):
    """Returns real local model registry status, metrics, comparison table, and backends."""

    permission_classes = [IsAuthenticated]

    def get(self, request):
        registry = load_registry()
        cls_active_ver = registry.get("classification", {}).get("active_version")
        reg_active_ver = registry.get("regression", {}).get("active_version")

        cls_active = next(
            (m for m in registry.get("classification", {}).get("models", []) if m["version"] == cls_active_ver),
            None,
        )
        reg_active = next(
            (m for m in registry.get("regression", {}).get("models", []) if m["version"] == reg_active_ver),
            None,
        )

        feedback_total = PredictionFeedback.objects.count()
        db_models = MLModelSerializer(MLModel.objects.all()[:20], many=True).data

        return Response(
            {
                "available_backends": detect_available_dl_backends(),
                "classification": {
                    "active_version": cls_active_ver,
                    "active_model": cls_active,
                    "history_count": len(registry.get("classification", {}).get("models", [])),
                },
                "regression": {
                    "active_version": reg_active_ver,
                    "active_model": reg_active,
                    "history_count": len(registry.get("regression", {}).get("models", [])),
                },
                "feedback_corrections_count": feedback_total,
                "registered_db_models": db_models,
            }
        )


def _sync_registry_entry_to_db(task: str, entry: dict, user=None) -> MLModel:
    MLModel.objects.filter(task=task, is_active=True).exclude(version=entry["version"]).update(
        is_active=False, status="archived"
    )
    obj, _ = MLModel.objects.update_or_create(
        version=entry["version"],
        defaults={
            "name": f"RecycLens {task.title()} ({entry['version']})",
            "task": task,
            "algorithm": entry.get("algorithm", ""),
            "artifact_path": entry.get("artifact_path", ""),
            "status": "active",
            "is_active": True,
            "is_development_data": bool(entry.get("is_development_data", False)),
            "dataset_source": entry.get("dataset_source", ""),
            "metrics_json": entry.get("metrics", {}),
            "trained_by": user if getattr(user, "is_authenticated", False) else None,
        },
    )
    return obj


class TrainModelView(APIView):
    """Trigger genuine local training for CNN-hybrid classifier or regression suite."""

    permission_classes = [IsSuperAdmin]

    def post(self, request):
        task = request.data.get("task", "regression")
        if task == "classification":
            sample_dir = Path(request.data.get("dataset_dir") or (DATASETS_DIR / "sample_images"))
            is_dev = True
            if not sample_dir.exists() or not any(sample_dir.iterdir()):
                generate_development_image_dataset(sample_dir, images_per_class=24, size=128)
            epochs = max(4, min(40, int(request.data.get("epochs", 12))))
            res = train_hybrid_cnn_classifier(
                dataset_dir=sample_dir,
                epochs=epochs,
                augment_copies=1,
                is_development_data=is_dev,
                dataset_source=str(sample_dir.name),
            )
            clear_classifier_cache()
            entry = {
                "version": res["version"],
                "artifact_path": res["artifact_path"],
                "algorithm": "NumPy CNN + OpenCV Descriptor Hybrid Ensemble",
                "metrics": res["metrics"],
                "dataset_source": str(sample_dir.name),
                "is_development_data": is_dev,
            }
            db_model = _sync_registry_entry_to_db("classification", entry, request.user)
            ModelEvaluation.objects.create(
                ml_model=db_model,
                evaluation_name="Stratified Held-out Split",
                sample_count=res["metrics"].get("held_out_test_count", 0),
                primary_metric_name="accuracy",
                primary_metric_value=res["metrics"].get("accuracy", 0.0),
                metrics_json=res["metrics"],
                confusion_matrix=res["metrics"].get("confusion_matrix", []),
            )
            log_audit_event(
                user=request.user,
                action="ml.train_classification",
                resource_type="MLModel",
                resource_id=res["version"],
                description=f"Trained local classification model {res['version']}.",
                request=request,
            )
            return Response(res, status=status.HTTP_201_CREATED)

        if task == "regression":
            cv_folds = max(3, min(10, int(request.data.get("cv_folds", 5))))
            res = train_and_compare_regressors(cv_folds=cv_folds)
            clear_regressor_cache()
            entry = {
                "version": res["version"],
                "artifact_path": res["artifact_path"],
                "algorithm": res["selected_name"],
                "metrics": res["metrics"],
                "dataset_source": res["metrics"].get("dataset_source", ""),
                "is_development_data": res["metrics"].get("is_development_data", True),
            }
            db_model = _sync_registry_entry_to_db("regression", entry, request.user)
            ModelEvaluation.objects.create(
                ml_model=db_model,
                evaluation_name=f"{cv_folds}-Fold CV & Held-out Test",
                sample_count=res["metrics"].get("test_count", 0),
                primary_metric_name="r2_score",
                primary_metric_value=res["metrics"]["best_metrics"].get("r2_score", 0.0),
                metrics_json=res["metrics"],
            )
            log_audit_event(
                user=request.user,
                action="ml.train_regression",
                resource_type="MLModel",
                resource_id=res["version"],
                description=f"Trained and compared regression suite ({res['version']}). Selected {res['selected_name']}.",
                request=request,
            )
            return Response(res, status=status.HTTP_201_CREATED)

        return Response({"detail": f"Unknown training task '{task}'."}, status=400)


class MLModelViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MLModel.objects.prefetch_related("evaluations").all()
    serializer_class = MLModelSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["task", "status", "is_active"]


class TrainingDatasetViewSet(viewsets.ModelViewSet):
    queryset = TrainingDataset.objects.all()
    serializer_class = TrainingDatasetSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"], permission_classes=[IsSuperAdmin])
    def scan_local(self, request):
        """Scan ml_engine/datasets/sample_images for class distribution and duplicates."""
        target = Path(request.data.get("path") or (DATASETS_DIR / "sample_images"))
        if not target.exists():
            return Response({"detail": f"Directory not found: {target}"}, status=404)

        seen_hashes: set[str] = set()
        duplicates = 0
        distribution: dict[str, int] = {}
        total = 0

        for subdir in sorted(d for d in target.iterdir() if d.is_dir()):
            count = 0
            for file_path in subdir.iterdir():
                if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS:
                    digest = sha256_file(file_path)
                    if digest in seen_hashes:
                        duplicates += 1
                    else:
                        seen_hashes.add(digest)
                    count += 1
                    total += 1
            distribution[subdir.name] = count

        dataset, _ = TrainingDataset.objects.update_or_create(
            name=request.data.get("name", f"Local Dataset ({target.name})"),
            defaults={
                "storage_path": str(target),
                "total_items": total,
                "duplicate_count": duplicates,
                "class_distribution": distribution,
                "split_config": {"train": 0.7, "validation": 0.1, "test": 0.2},
                "status": "development" if "sample" in target.name.lower() else "ready",
                "is_development_data": "sample" in target.name.lower(),
                "created_by": request.user,
            },
        )
        return Response(self.get_serializer(dataset).data)


class PredictionFeedbackViewSet(viewsets.ModelViewSet):
    queryset = PredictionFeedback.objects.select_related("assessment", "submitted_by").all()
    serializer_class = PredictionFeedbackSerializer
    permission_classes = [IsInspectorOrAbove]
    filterset_fields = ["predicted_category", "corrected_category", "is_reviewed"]

    def perform_create(self, serializer):
        fb = serializer.save(submitted_by=self.request.user)
        log_audit_event(
            user=self.request.user,
            action="classification.feedback_submitted",
            resource_type="PredictionFeedback",
            resource_id=str(fb.id),
            description=f"Corrected {fb.predicted_category} -> {fb.corrected_category} on {fb.assessment.reference_code}.",
            request=self.request,
        )
