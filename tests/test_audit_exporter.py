"""Tests for audit log CSV exporter."""

import pytest

from apps.audit.exporter import export_audit_logs_csv
from apps.audit.models import AuditLog

pytestmark = pytest.mark.django_db


def test_export_audit_logs_csv():
    log = AuditLog.objects.create(action="test.action", resource_type="System", description="OK")
    out = export_audit_logs_csv([log]).decode("utf-8-sig")
    assert "test.action" in out
    assert "Timestamp (UTC)" in out
