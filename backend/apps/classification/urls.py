from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.classification.views import (
    MLModelViewSet,
    ModelIntelligenceOverviewView,
    PredictionFeedbackViewSet,
    TrainModelView,
    TrainingDatasetViewSet,
)

router = DefaultRouter()
router.register("models", MLModelViewSet, basename="ml-model")
router.register("datasets", TrainingDatasetViewSet, basename="training-dataset")
router.register("feedback", PredictionFeedbackViewSet, basename="prediction-feedback")

urlpatterns = [
    path("overview/", ModelIntelligenceOverviewView.as_view(), name="ml-overview"),
    path("train/", TrainModelView.as_view(), name="ml-train"),
    path("", include(router.urls)),
]
