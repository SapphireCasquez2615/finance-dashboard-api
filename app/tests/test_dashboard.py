"""Tests for /api/v1/dashboard endpoints."""

from app.models.models import RoleEnum
from app.tests.conftest import auth_header, create_test_user


INCOME_RECORD = {
    "amount": 5000.00,
    "type": "income",
    "category": "Salary",
    "date": "2026-03-01T00:00:00Z",
    "description": "March salary",
}

EXPENSE_RECORD = {
    "amount": 1200.00,
    "type": "expense",
    "category": "Rent",
    "date": "2026-03-05T00:00:00Z",
    "description": "March rent",
}


def test_dashboard_analyst_access(client, db):
    # Seed data with admin
    _, admin_token = create_test_user(db, username="da", email="da@ex.com", role=RoleEnum.ADMIN)
    client.post("/api/v1/records", json=INCOME_RECORD, headers=auth_header(admin_token))
    client.post("/api/v1/records", json=EXPENSE_RECORD, headers=auth_header(admin_token))

    # Analyst can access dashboard
    _, analyst_token = create_test_user(db, username="an", email="an@ex.com", role=RoleEnum.ANALYST)
    resp = client.get("/api/v1/dashboard/summary", headers=auth_header(analyst_token))
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_income"] == "5000.00"
    assert data["total_expenses"] == "1200.00"
    assert data["net_balance"] == "3800.00"
    assert data["record_count"] == 2
    assert len(data["category_totals"]) == 2
    assert len(data["recent_activity"]) == 2


def test_dashboard_admin_access(client, db):
    _, admin_token = create_test_user(db, username="da2", email="da2@ex.com", role=RoleEnum.ADMIN)
    resp = client.get("/api/v1/dashboard/summary", headers=auth_header(admin_token))
    assert resp.status_code == 200


def test_dashboard_viewer_forbidden(client, db):
    _, viewer_token = create_test_user(db, role=RoleEnum.VIEWER)
    resp = client.get("/api/v1/dashboard/summary", headers=auth_header(viewer_token))
    assert resp.status_code == 403


def test_dashboard_unauthenticated(client, db):
    resp = client.get("/api/v1/dashboard/summary")
    assert resp.status_code == 401
