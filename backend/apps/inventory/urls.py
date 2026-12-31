from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.inventory.views import InventoryItemViewSet, MaterialBatchViewSet

router = DefaultRouter()
router.register("batches", MaterialBatchViewSet, basename="material-batch")
router.register("items", InventoryItemViewSet, basename="inventory-item")

urlpatterns = [path("", include(router.urls))]
