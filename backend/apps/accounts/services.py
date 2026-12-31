"""Account lifecycle and security activity domain services."""

from __future__ import annotations

from typing import Any

from apps.audit.models import AuditLog


SECURITY_ACTIONS = (
    "auth.login",
    "auth.logout",
    "auth.register",
    "auth.password_change",
    "auth.password_reset_requested",
    "auth.password_reset_completed",
    "profile.update",
)


def get_user_security_activity(user, limit: int = 20) -> list[dict[str, Any]]:
    """Return recent security-relevant audit entries for a specific user."""
    logs = (
        AuditLog.objects.filter(user=user, action__in=SECURITY_ACTIONS)
        .order_by("-created_at")[: max(1, min(limit, 100))]
    )
    return [
        {
            "id": str(log.id),
            "action": log.action,
            "description": log.description,
            "ip_address": log.ip_address,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]


def deactivate_user_safely(actor, target) -> tuple[bool, str]:
    """Deactivate a user account while preventing accidental self-deactivation."""
    if actor.id == target.id:
        return False, "You cannot deactivate your own active account."
    if not target.is_active:
        return True, "Account is already inactive."
    target.is_active = False
    target.save(update_fields=["is_active"])
    return True, f"Account {target.email} deactivated successfully."
