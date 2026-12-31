from rest_framework import serializers, viewsets

from apps.audit.models import AuditLog, SystemConfiguration
from apps.audit.services import log_audit_event
from apps.core.permissions import IsAdminOrManager, IsSuperAdmin


class AuditLogSerializer(serializers.ModelSerializer):
    user_email = serializers.CharField(source="user.email", read_only=True, default="system")
    user_name = serializers.CharField(source="user.full_name", read_only=True, default="System")

    class Meta:
        model = AuditLog
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "action",
            "resource_type",
            "resource_id",
            "description",
            "metadata",
            "ip_address",
            "user_agent",
            "created_at",
        ]


class SystemConfigurationSerializer(serializers.ModelSerializer):
    updated_by_name = serializers.CharField(source="updated_by.full_name", read_only=True, default=None)

    class Meta:
        model = SystemConfiguration
        fields = [
            "id",
            "key",
            "value_json",
            "description",
            "category",
            "updated_by",
            "updated_by_name",
            "updated_at",
        ]
        read_only_fields = ["id", "updated_by", "updated_at"]


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AuditLog.objects.select_related("user").all()
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminOrManager]
    filterset_fields = ["action", "resource_type", "user"]
    search_fields = ["action", "description", "resource_id", "user__email"]


class SystemConfigurationViewSet(viewsets.ModelViewSet):
    queryset = SystemConfiguration.objects.select_related("updated_by").all()
    serializer_class = SystemConfigurationSerializer
    permission_classes = [IsSuperAdmin]
    lookup_field = "key"
    pagination_class = None

    def perform_update(self, serializer):
        cfg = serializer.save(updated_by=self.request.user)
        log_audit_event(
            user=self.request.user,
            action="config.update",
            resource_type="SystemConfiguration",
            resource_id=cfg.key,
            description=f"Updated configuration key '{cfg.key}'.",
            request=self.request,
        )
