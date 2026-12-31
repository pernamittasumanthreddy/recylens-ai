from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.materials.views import (
    MaterialCategoryViewSet,
    MaterialImageViewSet,
    MaterialRateHistoryViewSet,
    MaterialRateViewSet,
    MaterialSubtypeViewSet,
)

router = DefaultRouter()
router.register("categories", MaterialCategoryViewSet, basename="material-category")
router.register("subtypes", MaterialSubtypeViewSet, basename="material-subtype")
router.register("rates", MaterialRateViewSet, basename="material-rate")
router.register("rate-history", MaterialRateHistoryViewSet, basename="material-rate-history")
router.register("images", MaterialImageViewSet, basename="material-image")

urlpatterns = [path("", include(router.urls))]
