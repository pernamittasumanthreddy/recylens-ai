"""Serializers for authentication, registration, user management, and RBAC."""

from __future__ import annotations

from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.accounts.models import Role, User
from apps.core.permissions import ROLE_CUSTOMER


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "permissions_json", "is_system"]


class UserSummarySerializer(serializers.ModelSerializer):
    role_code = serializers.CharField(read_only=True)
    role_name = serializers.CharField(read_only=True)
    organization_name = serializers.CharField(source="organization.name", read_only=True, default=None)
    recycling_center_name = serializers.CharField(
        source="recycling_center.name", read_only=True, default=None
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "job_title",
            "department",
            "role",
            "role_code",
            "role_name",
            "organization",
            "organization_name",
            "recycling_center",
            "recycling_center_name",
            "preferred_unit",
            "preferred_currency",
            "bio",
            "is_active",
            "is_verified",
            "date_joined",
            "last_login",
        ]
        read_only_fields = ["id", "date_joined", "last_login", "is_verified"]


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    organization_name = serializers.CharField(required=False, allow_blank=True, write_only=True)

    class Meta:
        model = User
        fields = [
            "email",
            "full_name",
            "phone",
            "job_title",
            "password",
            "password_confirm",
            "organization_name",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        org_name = validated_data.pop("organization_name", "").strip()
        password = validated_data.pop("password")
        role, _ = Role.objects.get_or_create(
            code=ROLE_CUSTOMER,
            defaults={"name": "Customer", "description": "Standard platform user submitting recyclable analyses."},
        )
        org = None
        if org_name:
            from apps.organizations.models import Organization

            org, _ = Organization.objects.get_or_create(
                name=org_name,
                defaults={"org_type": "individual_business", "contact_email": validated_data["email"]},
            )
        user = User.objects.create_user(
            password=password,
            role=role,
            organization=org,
            is_active=True,
            is_verified=True,
            **validated_data,
        )
        return user


class RecycLensTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["email"] = user.email
        token["full_name"] = user.full_name
        token["role_code"] = user.role_code
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSummarySerializer(self.user).data
        return data


class ProfileUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["full_name", "phone", "job_title", "department", "preferred_unit", "preferred_currency", "bio"]


class ChangePasswordSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, validators=[validate_password])


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, validators=[validate_password])


class AdminUserWriteSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "phone",
            "job_title",
            "department",
            "role",
            "organization",
            "recycling_center",
            "is_active",
            "is_verified",
            "password",
        ]

    def create(self, validated_data):
        password = validated_data.pop("password", None) or "RecycLens@2026!"
        return User.objects.create_user(password=password, **validated_data)

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance
