from rest_framework import serializers

from apps.organizations.models import Organization, RecyclingCenter, ScrapDealer


class OrganizationSerializer(serializers.ModelSerializer):
    member_count = serializers.IntegerField(source="members.count", read_only=True)
    center_count = serializers.IntegerField(source="recycling_centers.count", read_only=True)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "org_type",
            "registration_number",
            "contact_email",
            "contact_phone",
            "address",
            "city",
            "country",
            "is_active",
            "member_count",
            "center_count",
            "created_at",
            "updated_at",
        ]


class RecyclingCenterSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = RecyclingCenter
        fields = [
            "id",
            "organization",
            "organization_name",
            "name",
            "facility_code",
            "address",
            "city",
            "capacity_tonnes_per_day",
            "accepted_categories",
            "operating_hours",
            "manager_name",
            "contact_phone",
            "is_operational",
            "created_at",
            "updated_at",
        ]


class ScrapDealerSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)

    class Meta:
        model = ScrapDealer
        fields = [
            "id",
            "organization",
            "organization_name",
            "business_name",
            "license_number",
            "contact_person",
            "email",
            "phone",
            "city",
            "specialized_categories",
            "reliability_rating",
            "is_verified",
            "created_at",
            "updated_at",
        ]
