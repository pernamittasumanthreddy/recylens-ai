from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.organizations.views import OrganizationViewSet, RecyclingCenterViewSet, ScrapDealerViewSet

router = DefaultRouter()
router.register("organizations", OrganizationViewSet, basename="organization")
router.register("centers", RecyclingCenterViewSet, basename="recycling-center")
router.register("dealers", ScrapDealerViewSet, basename="scrap-dealer")

urlpatterns = [path("", include(router.urls))]
