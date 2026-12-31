"""End-to-end Django REST API tests covering auth, RBAC, analyze pipeline, rates, and PDF exports."""

from __future__ import annotations

import io
from decimal import Decimal

import pytest
from PIL import Image
from rest_framework.test import APIClient

from apps.accounts.models import Role, User
from apps.core.permissions import ROLE_CUSTOMER, ROLE_INSPECTOR, ROLE_SUPER_ADMIN
from apps.materials.models import MaterialCategory, MaterialRate, MaterialSubtype


pytestmark = pytest.mark.django_db


def _make_test_image(color=(180, 110, 60)) -> io.BytesIO:
    buf = io.BytesIO()
    Image.new("RGB", (128, 128), color=color).save(buf, format="PNG")
    buf.seek(0)
    buf.name = "specimen.png"
    return buf


@pytest.fixture
def seeded_env():
    admin_role = Role.objects.create(code=ROLE_SUPER_ADMIN, name="Super Administrator")
    insp_role = Role.objects.create(code=ROLE_INSPECTOR, name="Material Inspector")
    cust_role = Role.objects.create(code=ROLE_CUSTOMER, name="Customer")

    admin = User.objects.create_user("admin@test.local", "StrongPass!23", full_name="Admin User", role=admin_role, is_staff=True, is_superuser=True)
    inspector = User.objects.create_user("insp@test.local", "StrongPass!23", full_name="Inspector User", role=insp_role)
    customer = User.objects.create_user("cust@test.local", "StrongPass!23", full_name="Customer User", role=cust_role)

    cat_metals = MaterialCategory.objects.create(code="metals", name="Metals", default_processing_cost_per_kg=Decimal("0.16"))
    cat_plastic = MaterialCategory.objects.create(code="plastic", name="Plastic", default_processing_cost_per_kg=Decimal("0.10"))

    sub_copper = MaterialSubtype.objects.create(category=cat_metals, code="copper", name="Copper")
    sub_pet = MaterialSubtype.objects.create(category=cat_plastic, code="pet", name="PET")

    rate_copper = MaterialRate.objects.create(subtype=sub_copper, rate_per_kg=Decimal("7.50"), processing_cost_per_kg=Decimal("0.16"))
    MaterialRate.objects.create(subtype=sub_pet, rate_per_kg=Decimal("0.45"), processing_cost_per_kg=Decimal("0.10"))

    return {"admin": admin, "inspector": inspector, "customer": customer, "rate_copper": rate_copper, "sub_copper": sub_copper}


def test_health_endpoint_confirms_zero_external_apis():
    client = APIClient()
    res = client.get("/api/v1/health/")
    assert res.status_code == 200
    assert res.data["external_apis"] is False
    assert res.data["offline_capable"] is True


def test_register_login_and_me(seeded_env):
    client = APIClient()
    reg = client.post(
        "/api/v1/auth/register/",
        {
            "email": "new@test.local",
            "full_name": "New Tester",
            "password": "ComplexPassword!99",
            "password_confirm": "ComplexPassword!99",
        },
        format="json",
    )
    assert reg.status_code == 201
    token = reg.data["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    me = client.get("/api/v1/auth/me/")
    assert me.status_code == 200
    assert me.data["email"] == "new@test.local"


def test_rbac_blocks_customer_from_updating_rates(seeded_env):
    client = APIClient()
    client.force_authenticate(user=seeded_env["customer"])
    res = client.patch(
        f"/api/v1/materials/rates/{seeded_env['rate_copper'].id}/",
        {"rate_per_kg": "9.00"},
        format="json",
    )
    assert res.status_code == 403

    client.force_authenticate(user=seeded_env["admin"])
    ok = client.patch(
        f"/api/v1/materials/rates/{seeded_env['rate_copper'].id}/",
        {"rate_per_kg": "8.25", "reason": "Test admin revision"},
        format="json",
    )
    assert ok.status_code == 200
    assert ok.data["rate_per_kg"] == "8.2500"


def test_full_analyze_correct_and_pdf_export_workflow(seeded_env):
    client = APIClient()
    client.force_authenticate(user=seeded_env["inspector"])

    analyze = client.post(
        "/api/v1/valuation/analyze/",
        {
            "image": _make_test_image(),
            "weight_value": "25",
            "weight_unit": "kg",
            "packaging_weight_kg": "1",
            "contamination_pct": "6",
            "estimated_purity_pct": "92",
            "override_category": "metals",
            "override_subtype": "copper",
        },
        format="multipart",
    )
    assert analyze.status_code == 201
    aid = analyze.data["id"]
    assert float(analyze.data["quantity"]["net_weight_kg"]) == 24.0
    assert float(analyze.data["valuation"]["estimated_net_recovery_value"]) > 0
    assert len(analyze.data["pipeline_trace"]) == 6

    # Correct classification
    corr = client.post(
        f"/api/v1/valuation/assessments/{aid}/correct_classification/",
        {"category_code": "plastic", "subtype_code": "pet", "comment": "Verified resin #1"},
        format="json",
    )
    assert corr.status_code == 200
    assert corr.data["was_manually_corrected"] is True
    assert corr.data["subtype_code"] == "pet"

    # Download generated PDF
    pdf = client.get(f"/api/v1/reports/assessments/{aid}/pdf/")
    assert pdf.status_code == 200
    assert pdf["Content-Type"] == "application/pdf"
    assert pdf.content[:4] == b"%PDF"

    # Download CSV & Excel exports
    csv_res = client.get("/api/v1/reports/export/csv/")
    assert csv_res.status_code == 200
    xlsx_res = client.get("/api/v1/reports/export/excel/")
    assert xlsx_res.status_code == 200

    # Analytics reflects persisted record
    dash = client.get("/api/v1/analytics/overview/")
    assert dash.status_code == 200
    assert dash.data["kpis"]["total_assessments"] == 1
