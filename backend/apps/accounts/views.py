"""Authentication, profile, password reset, and user management endpoints."""

from __future__ import annotations

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.models import PasswordResetToken, Role, User
from apps.accounts.serializers import (
    AdminUserWriteSerializer,
    ChangePasswordSerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    ProfileUpdateSerializer,
    RecycLensTokenObtainPairSerializer,
    RegisterSerializer,
    RoleSerializer,
    UserSummarySerializer,
)
from apps.audit.services import log_audit_event
from apps.core.permissions import IsAdminOrManager, IsSuperAdmin


class LoginView(TokenObtainPairView):
    permission_classes = [AllowAny]
    serializer_class = RecycLensTokenObtainPairSerializer

    def post(self, request, *args, **kwargs):
        response = super().post(request, *args, **kwargs)
        if response.status_code == 200:
            email = request.data.get("email", "")
            user = User.objects.filter(email=email.lower()).first()
            if user:
                log_audit_event(
                    user=user,
                    action="auth.login",
                    resource_type="User",
                    resource_id=str(user.id),
                    description=f"User {user.email} signed in.",
                    request=request,
                )
        return response


class RefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        refresh["email"] = user.email
        refresh["full_name"] = user.full_name
        refresh["role_code"] = user.role_code
        log_audit_event(
            user=user,
            action="auth.register",
            resource_type="User",
            resource_id=str(user.id),
            description=f"New account registered for {user.email}.",
            request=request,
        )
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSummarySerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        log_audit_event(
            user=request.user,
            action="auth.logout",
            resource_type="User",
            resource_id=str(request.user.id),
            description=f"User {request.user.email} signed out.",
            request=request,
        )
        return Response({"detail": "Signed out successfully."})


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(UserSummarySerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileUpdateSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        log_audit_event(
            user=request.user,
            action="profile.update",
            resource_type="User",
            resource_id=str(request.user.id),
            description="Updated personal profile settings.",
            request=request,
        )
        return Response(UserSummarySerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["current_password"]):
            return Response({"detail": "Current password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        log_audit_event(
            user=user,
            action="auth.password_change",
            resource_type="User",
            resource_id=str(user.id),
            description="Password changed via profile security screen.",
            request=request,
        )
        return Response({"detail": "Password updated successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower()
        user = User.objects.filter(email=email, is_active=True).first()
        token_value = None
        if user:
            token_obj = PasswordResetToken.issue_for(user)
            token_value = token_obj.token
            log_audit_event(
                user=user,
                action="auth.password_reset_requested",
                resource_type="User",
                resource_id=str(user.id),
                description="Local offline password reset token generated.",
                request=request,
            )
        # Local offline workflow: return token explicitly so no external SMTP service is needed.
        return Response(
            {
                "detail": "If an active account matches that email, a local reset token has been generated.",
                "local_reset_token": token_value,
                "offline_workflow_notice": (
                    "RecycLens AI operates without external email services. "
                    "Use this local token to complete your password reset."
                ),
            }
        )


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reset_token = PasswordResetToken.objects.select_related("user").filter(
            token=serializer.validated_data["token"]
        ).first()
        if not reset_token or not reset_token.is_valid:
            return Response(
                {"detail": "Invalid or expired password reset token."}, status=status.HTTP_400_BAD_REQUEST
            )
        user = reset_token.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        reset_token.is_used = True
        reset_token.save(update_fields=["is_used"])
        log_audit_event(
            user=user,
            action="auth.password_reset_completed",
            resource_type="User",
            resource_id=str(user.id),
            description="Password reset completed using local token.",
            request=request,
        )
        return Response({"detail": "Password has been reset successfully. You may now sign in."})


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None


class UserManagementViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("role", "organization", "recycling_center").all()
    filterset_fields = ["is_active", "role__code", "organization"]
    search_fields = ["email", "full_name", "job_title", "department"]
    ordering_fields = ["date_joined", "full_name", "email"]

    def get_permissions(self):
        if self.action in ("create", "destroy"):
            return [IsSuperAdmin()]
        return [IsAdminOrManager()]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return AdminUserWriteSerializer
        return UserSummarySerializer

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response({"detail": "You cannot deactivate your own account."}, status=400)
        user.is_active = not user.is_active
        user.save(update_fields=["is_active"])
        log_audit_event(
            user=request.user,
            action="user.toggle_active",
            resource_type="User",
            resource_id=str(user.id),
            description=f"Set user {user.email} active={user.is_active}.",
            request=request,
        )
        return Response(UserSummarySerializer(user).data)
