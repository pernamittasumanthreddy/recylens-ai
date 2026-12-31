"""Helper service to record audit log events safely."""

from __future__ import annotations

import logging
from typing import Any

from apps.audit.models import AuditLog

logger = logging.getLogger("recyclens.audit")


def _extract_ip(request) -> str | None:
    if request is None:
        return None
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def log_audit_event(
    *,
    user=None,
    action: str,
    resource_type: str,
    resource_id: str = "",
    description: str = "",
    metadata: dict[str, Any] | None = None,
    request=None,
) -> AuditLog | None:
    try:
        ua = request.META.get("HTTP_USER_AGENT", "")[:255] if request is not None else ""
        return AuditLog.objects.create(
            user=user if getattr(user, "is_authenticated", False) else None,
            action=action,
            resource_type=resource_type,
            resource_id=str(resource_id),
            description=description,
            metadata=metadata or {},
            ip_address=_extract_ip(request),
            user_agent=ua,
        )
    except Exception as exc:
        logger.warning("Failed to record audit event %s: %s", action, exc)
        return None
