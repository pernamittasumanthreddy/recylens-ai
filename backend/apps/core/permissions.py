"""Role-based access control permissions for RecycLens AI."""

from rest_framework.permissions import BasePermission, SAFE_METHODS


ROLE_SUPER_ADMIN = "super_admin"
ROLE_CENTER_MANAGER = "recycling_center_manager"
ROLE_INSPECTOR = "material_inspector"
ROLE_SCRAP_DEALER = "scrap_dealer"
ROLE_CUSTOMER = "customer"

ALL_ROLES = [
    ROLE_SUPER_ADMIN,
    ROLE_CENTER_MANAGER,
    ROLE_INSPECTOR,
    ROLE_SCRAP_DEALER,
    ROLE_CUSTOMER,
]

ADMIN_AND_MANAGER_ROLES = {ROLE_SUPER_ADMIN, ROLE_CENTER_MANAGER}
INSPECTION_ROLES = {ROLE_SUPER_ADMIN, ROLE_CENTER_MANAGER, ROLE_INSPECTOR}
TRADING_ROLES = {ROLE_SUPER_ADMIN, ROLE_CENTER_MANAGER, ROLE_SCRAP_DEALER}


def user_has_role(user, allowed_roles: set[str]) -> bool:
    if not user or not user.is_authenticated:
        return False
    if getattr(user, "is_superuser", False):
        return True
    role_code = getattr(getattr(user, "role", None), "code", None)
    return role_code in allowed_roles


class IsSuperAdmin(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(request.user, {ROLE_SUPER_ADMIN})


class IsSuperAdminOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return user_has_role(request.user, {ROLE_SUPER_ADMIN})


class IsAdminOrManager(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(request.user, ADMIN_AND_MANAGER_ROLES)


class IsAdminOrManagerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return bool(request.user and request.user.is_authenticated)
        return user_has_role(request.user, ADMIN_AND_MANAGER_ROLES)


class IsInspectorOrAbove(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(request.user, INSPECTION_ROLES)


class IsTradingRole(BasePermission):
    def has_permission(self, request, view):
        return user_has_role(request.user, TRADING_ROLES)


class IsOwnerOrAdminOrManager(BasePermission):
    def has_object_permission(self, request, view, obj):
        if user_has_role(request.user, ADMIN_AND_MANAGER_ROLES):
            return True
        owner = getattr(obj, "created_by", None) or getattr(obj, "user", None)
        return owner == request.user
