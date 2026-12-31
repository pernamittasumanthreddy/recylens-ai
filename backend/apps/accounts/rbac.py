"""Explicit RBAC capability matrix and identity normalization helpers."""

from __future__ import annotations

from apps.core.permissions import (
    ROLE_CENTER_MANAGER,
    ROLE_CUSTOMER,
    ROLE_INSPECTOR,
    ROLE_SCRAP_DEALER,
    ROLE_SUPER_ADMIN,
)

ROLE_CAPABILITIES: dict[str, set[str]] = {
    ROLE_SUPER_ADMIN: {
        "users:manage",
        "orgs:manage",
        "materials:manage",
        "rates:update",
        "ml:train",
        "assessments:create",
        "assessments:correct",
        "inventory:manage",
        "transactions:manage",
        "reports:export",
        "audit:view",
        "config:manage",
    },
    ROLE_CENTER_MANAGER: {
        "orgs:view",
        "users:view",
        "assessments:create",
        "assessments:correct",
        "inventory:manage",
        "transactions:manage",
        "reports:export",
        "audit:view",
    },
    ROLE_INSPECTOR: {
        "assessments:create",
        "assessments:correct",
        "reports:export",
        "inventory:view",
    },
    ROLE_SCRAP_DEALER: {
        "assessments:create",
        "inventory:view",
        "transactions:manage",
        "reports:export",
    },
    ROLE_CUSTOMER: {
        "assessments:create",
        "reports:export",
    },
}


def normalize_email(raw: str) -> str:
    return (raw or "").strip().lower()


def role_has_capability(role_code: str, capability: str) -> bool:
    return capability in ROLE_CAPABILITIES.get(role_code, set())


def list_capabilities_for_role(role_code: str) -> list[str]:
    return sorted(ROLE_CAPABILITIES.get(role_code, set()))
