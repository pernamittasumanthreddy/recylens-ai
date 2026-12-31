from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.valuation.views import AnalyzeMaterialView, MaterialAssessmentViewSet

router = DefaultRouter()
router.register("assessments", MaterialAssessmentViewSet, basename="assessment")

urlpatterns = [
    path("analyze/", AnalyzeMaterialView.as_view(), name="analyze-material"),
    path("", include(router.urls)),
]
