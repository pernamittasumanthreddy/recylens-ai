"""Integration tests for auth lifecycle, offline password reset, and organizations CRUD."""

import pytest
from rest_framework.test import APIClient

from apps.accounts.models import Role, User
from apps.core.permissions import ROLE_CUSTOMER, ROLE_SUPER_ADMIN

pytestmark = pytest.mark.django_db


@pytest.fixture
def accounts_setup():
    admin_role = Role.objects.create(code=ROLE_SUPER_ADMIN, name="Super Administrator")
    cust_role = Role.objects.create(code=ROLE_CUSTOMER, name="Customer")
    admin = User.objects.create_user(
        "admin@orgs.local", "StrongPass!23", full_name="Org Admin", role=admin_role, is_staff=True, is_superuser=True
    )
    customer = User.objects.create_user("cust@orgs.local", "StrongPass!23", full_name="Cust", role=cust_role)
    return admin, customer


def test_offline_password_reset_flow(accounts_setup):
    _, customer = accounts_setup
    client = APIClient()
    req = client.post("/api/v1/auth/password-reset/request/", {"email": customer.email}, format="json")
    assert req.status_code == 200
    token = req.data["local_reset_token"]
    assert token

    confirm = client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": token, "new_password": "NewStrongPassword!9"},
        format="json",
    )
    assert confirm.status_code == 200
    # Reusing consumed token must fail
    reuse = client.post(
        "/api/v1/auth/password-reset/confirm/",
        {"token": token, "new_password": "AnotherPassword!9"},
        format="json",
    )
    assert reuse.status_code == 400


def test_organizations_centers_dealers_crud_and_rbac(accounts_setup):
    admin, customer = accounts_setup
    client = APIClient()

    # Customer cannot create organization
    client.force_authenticate(user=customer)
    denied = client.post("/api/v1/orgs/organizations/", {"name": "Blocked Corp"}, format="json")
    assert denied.status_code == 403

    # Admin creates organization, center, and dealer
    client.force_authenticate(user=admin)
    org = client.post(
        "/api/v1/orgs/organizations/",
        {"name": "EcoLoop Test Org", "org_type": "recycling_company", "city": "Portland"},
        format="json",
    )
    assert org.status_code == 201
    org_id = org.data["id"]

    center = client.post(
        "/api/v1/orgs/centers/",
        {
            "organization": org_id,
            "name": "Eastside Sorting Hub",
            "facility_code": "FAC-TEST-01",
            "city": "Portland",
            "capacity_tonnes_per_day": "12.50",
        },
        format="json",
    )
    assert center.status_code == 201

    dealer = client.post(
        "/api/v1/orgs/dealers/",
        {"organization": org_id, "business_name": "Metro Metals", "contact_person": "Alex"},
        format="json",
    )
    assert dealer.status_code == 201
