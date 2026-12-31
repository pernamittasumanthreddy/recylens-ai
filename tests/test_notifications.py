"""Tests for notification dispatch and role broadcast helpers."""

import pytest

from apps.accounts.models import Role, User
from apps.notifications.models import Notification
from apps.notifications.services import broadcast_to_role, notify_user

pytestmark = pytest.mark.django_db


def test_notify_and_broadcast():
    r = Role.objects.create(code="material_inspector", name="Inspector")
    u1 = User.objects.create_user("i1@local.test", "StrongPass!1", full_name="I1", role=r)
    u2 = User.objects.create_user("i2@local.test", "StrongPass!1", full_name="I2", role=r)
    notify_user(u1, "Alert", "Check lot", level="warning")
    assert Notification.objects.filter(recipient=u1, is_read=False).count() == 1
    sent = broadcast_to_role("material_inspector", "Retrain", "Model updated")
    assert sent == 2
    assert Notification.objects.filter(recipient=u2).count() == 1
