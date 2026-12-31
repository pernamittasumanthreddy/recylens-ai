"""Centralized local notification dispatch helpers."""

from __future__ import annotations

from apps.notifications.models import Notification


def notify_user(recipient, title: str, message: str, level: str = "info", category: str = "system", link: str = "") -> Notification:
    return Notification.objects.create(
        recipient=recipient,
        title=title[:160],
        message=message,
        level=level,
        category=category,
        link=link[:255],
    )


def broadcast_to_role(role_code: str, title: str, message: str, level: str = "info", category: str = "system") -> int:
    from apps.accounts.models import User

    recipients = User.objects.filter(role__code=role_code, is_active=True)
    objs = [
        Notification(recipient=u, title=title[:160], message=message, level=level, category=category)
        for u in recipients
    ]
    Notification.objects.bulk_create(objs)
    return len(objs)
