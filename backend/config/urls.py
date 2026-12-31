"""Master URL routing for RecycLens AI backend."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.core.views import HealthCheckView

api_v1_patterns = [
    path("health/", HealthCheckView.as_view(), name="api-health"),
    path("auth/", include("apps.accounts.urls")),
    path("orgs/", include("apps.organizations.urls")),
    path("materials/", include("apps.materials.urls")),
    path("ml/", include("apps.classification.urls")),
    path("valuation/", include("apps.valuation.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("transactions/", include("apps.transactions.urls")),
    path("analytics/", include("apps.analytics.urls")),
    path("reports/", include("apps.reports.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("audit/", include("apps.audit.urls")),
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(api_v1_patterns)),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
