"""Tests for RBAC capability matrix and identity normalization."""

from apps.accounts.rbac import list_capabilities_for_role, normalize_email, role_has_capability


def test_normalize_email():
    assert normalize_email("  Admin@RecycLens.LOCAL ") == "admin@recyclens.local"


def test_least_privilege_boundaries():
    assert role_has_capability("super_admin", "rates:update") is True
    assert role_has_capability("super_admin", "ml:train") is True
    assert role_has_capability("customer", "rates:update") is False
    assert role_has_capability("customer", "audit:view") is False
    assert role_has_capability("material_inspector", "assessments:correct") is True
    assert role_has_capability("scrap_dealer", "transactions:manage") is True
    assert "assessments:create" in list_capabilities_for_role("customer")
