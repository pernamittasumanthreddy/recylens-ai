from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.audit.views import AuditLogViewSet, SystemConfigurationViewSet

router = DefaultRouter()
router.register("logs", AuditLogViewSet, basename="audit-log")
router.register("config", SystemConfigurationViewSet, basename="system-config")

urlpatterns = [path("", include(router.urls))]
