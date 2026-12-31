"""Tests for local CSV, Excel, and PDF report generators."""

import csv
import io
from decimal import Decimal

import pytest
from openpyxl import load_workbook

from apps.accounts.models import User
from apps.materials.models import MaterialCategory, MaterialSubtype
from apps.quality.models import MaterialQuality
from apps.recommendations.models import RecoveryRecommendation
from apps.reports.generators import (
    generate_assessment_pdf_bytes,
    generate_assessments_csv_bytes,
    generate_assessments_excel_bytes,
)
from apps.valuation.models import MaterialAssessment, MaterialQuantity, ValuationPrediction

pytestmark = pytest.mark.django_db


def _create_sample_assessment():
    u = User.objects.create_user("rep@local.test", "StrongPass!1", full_name="Report Tester")
    cat = MaterialCategory.objects.create(code="metals", name="Metals")
    sub = MaterialSubtype.objects.create(category=cat, code="copper", name="Copper")
    qual = MaterialQuality.objects.create(overall_score=Decimal("88.0"), quality_grade="premium")
    qty = MaterialQuantity.objects.create(entered_value=Decimal("50"), entered_unit="kg", gross_weight_kg=Decimal("50"), net_weight_kg=Decimal("50"))
    val = ValuationPrediction.objects.create(
        prediction_source="trained_regression_model",
        model_algorithm="Linear Regression",
        base_material_rate_per_kg=Decimal("7.50"),
        quality_adjusted_rate_per_kg=Decimal("7.50"),
        processing_cost_per_kg=Decimal("0.16"),
        recoverable_pct=Decimal("88.0"),
        recoverable_weight_kg=Decimal("44.0"),
        gross_material_value=Decimal("330.00"),
        processing_cost=Decimal("8.00"),
        formula_net_value=Decimal("322.00"),
        estimated_net_recovery_value=Decimal("322.00"),
    )
    rec = RecoveryRecommendation.objects.create(method="direct_recycling", method_label="Direct Recycling", reason="Clean copper lot.")
    return MaterialAssessment.objects.create(
        user=u, category=cat, subtype=sub, quality=qual, quantity=qty, valuation=val, recommendation=rec,
        predicted_category_code="metals", classification_confidence=0.94, title="Test Copper Lot"
    )


def test_pdf_csv_and_excel_generation():
    a = _create_sample_assessment()
    pdf = generate_assessment_pdf_bytes(a)
    assert pdf.startswith(b"%PDF") and len(pdf) > 1500

    csv_bytes = generate_assessments_csv_bytes([a])
    rows = list(csv.reader(io.StringIO(csv_bytes.decode("utf-8-sig"))))
    assert len(rows) == 2
    assert rows[1][0] == a.reference_code

    xlsx_bytes = generate_assessments_excel_bytes([a])
    wb = load_workbook(io.BytesIO(xlsx_bytes))
    ws = wb.active
    assert ws.title == "Valuation Assessments"
    assert ws.max_row == 2
