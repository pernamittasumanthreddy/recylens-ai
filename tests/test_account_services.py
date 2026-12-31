"""Tests for account lifecycle and security activity services."""

import pytest

from apps.accounts.models import Role, User
from apps.accounts.services import deactivate_user_safely, get_user_security_activity
from apps.audit.models import AuditLog


pytestmark = pytest.mark.django_db


def test_security_activity_filters_and_prevents_self_deactivation():
    role = Role.objects.create(code="super_admin", name="Super Admin")
    u1 = User.objects.create_user("one@local.test", "StrongPass!1", full_name="One", role=role)
    u2 = User.objects.create_user("two@local.test", "StrongPass!1", full_name="Two", role=role)
    AuditLog.objects.create(user=u1, action="auth.login", resource_type="User", description="Logged in")
    AuditLog.objects.create(user=u1, action="material_rate.update", resource_type="MaterialRate", description="Rate edit")

    activity = get_user_security_activity(u1)
    assert len(activity) == 1
    assert activity[0]["action"] == "auth.login"

    ok_self, _ = deactivate_user_safely(u1, u1)
    assert ok_self is False
    ok_other, _ = deactivate_user_safely(u1, u2)
    assert ok_other is True
    u2.refresh_from_db()
    assert u2.is_active is False
