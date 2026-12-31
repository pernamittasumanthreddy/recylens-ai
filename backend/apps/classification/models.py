"""ML Model registry, evaluations, datasets, and prediction feedback models."""

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class MLModel(TimeStampedModel):
    TASK_CHOICES = [
        ("classification", "Material Classification (CNN)"),
        ("regression", "Recovery Value Regression"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("archived", "Archived"),
        ("untrained", "Untrained"),
        ("training", "Training"),
        ("failed", "Failed"),
    ]

    version = models.CharField(max_length=80, unique=True, db_index=True)
    name = models.CharField(max_length=160)
    task = models.CharField(max_length=32, choices=TASK_CHOICES, db_index=True)
    algorithm = models.CharField(max_length=140)
    artifact_path = models.CharField(max_length=500, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="active")
    is_active = models.BooleanField(default=False, db_index=True)
    is_development_data = models.BooleanField(default=False)
    dataset_source = models.CharField(max_length=255, blank=True, default="")
    metrics_json = models.JSONField(default=dict, blank=True)
    notes = models.TextField(blank=True, default="")
    trained_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.version} ({self.task})"


class ModelEvaluation(TimeStampedModel):
    ml_model = models.ForeignKey(MLModel, on_delete=models.CASCADE, related_name="evaluations")
    evaluation_name = models.CharField(max_length=140, default="Held-out Evaluation")
    sample_count = models.PositiveIntegerField(default=0)
    primary_metric_name = models.CharField(max_length=40, default="accuracy")
    primary_metric_value = models.FloatField(default=0.0)
    metrics_json = models.JSONField(default=dict, blank=True)
    confusion_matrix = models.JSONField(default=list, blank=True)
    notes = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["-created_at"]


class TrainingDataset(TimeStampedModel):
    STATUS_CHOICES = [
        ("ready", "Ready"),
        ("validating", "Validating"),
        ("invalid", "Invalid"),
        ("development", "Development Sample"),
    ]

    name = models.CharField(max_length=180, unique=True)
    description = models.TextField(blank=True, default="")
    task = models.CharField(max_length=32, default="classification")
    storage_path = models.CharField(max_length=500)
    total_items = models.PositiveIntegerField(default=0)
    duplicate_count = models.PositiveIntegerField(default=0)
    class_distribution = models.JSONField(default=dict, blank=True)
    split_config = models.JSONField(default=dict, blank=True)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="ready")
    is_development_data = models.BooleanField(default=False)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.name


class PredictionFeedback(TimeStampedModel):
    """Stores authorized human corrections of CNN predictions for model evaluation."""

    assessment = models.ForeignKey(
        "valuation.MaterialAssessment", on_delete=models.CASCADE, related_name="feedbacks"
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    predicted_category = models.CharField(max_length=60)
    predicted_confidence = models.FloatField(default=0.0)
    corrected_category = models.CharField(max_length=60)
    corrected_subtype = models.CharField(max_length=60, blank=True, default="")
    model_version = models.CharField(max_length=80, blank=True, default="")
    comment = models.TextField(blank=True, default="")
    is_reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.predicted_category} -> {self.corrected_category}"
