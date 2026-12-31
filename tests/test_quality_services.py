"""Tests for manual quality correction domain service."""

from decimal import Decimal

import pytest

from apps.quality.models import MaterialQuality
from apps.quality.services import apply_manual_quality_correction

pytestmark = pytest.mark.django_db


def test_manual_quality_correction_updates_grade_and_multiplier():
    q = MaterialQuality.objects.create(overall_score=Decimal("55.0"), quality_grade="average", rate_multiplier=Decimal("0.72"))
    updated = apply_manual_quality_correction(q, 91.5, inspector_notes="Lab verified")
    assert updated.quality_grade == "premium"
    assert float(updated.rate_multiplier) == 1.0
    assert updated.measured_physically is True
    assert updated.inspector_notes == "Lab verified"
