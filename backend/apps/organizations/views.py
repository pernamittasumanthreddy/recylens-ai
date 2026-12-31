from rest_framework import viewsets

from apps.core.permissions import IsAdminOrManagerOrReadOnly
from apps.organizations.models import Organization, RecyclingCenter, ScrapDealer
from apps.organizations.serializers import (
    OrganizationSerializer,
    RecyclingCenterSerializer,
    ScrapDealerSerializer,
)


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]
    filterset_fields = ["org_type", "is_active"]
    search_fields = ["name", "city", "contact_email"]


class RecyclingCenterViewSet(viewsets.ModelViewSet):
    queryset = RecyclingCenter.objects.select_related("organization").all()
    serializer_class = RecyclingCenterSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]
    filterset_fields = ["organization", "is_operational", "city"]
    search_fields = ["name", "facility_code", "city", "manager_name"]


class ScrapDealerViewSet(viewsets.ModelViewSet):
    queryset = ScrapDealer.objects.select_related("organization").all()
    serializer_class = ScrapDealerSerializer
    permission_classes = [IsAdminOrManagerOrReadOnly]
    filterset_fields = ["organization", "is_verified", "city"]
    search_fields = ["business_name", "contact_person", "license_number", "city"]
