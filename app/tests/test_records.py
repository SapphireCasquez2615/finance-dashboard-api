"""Tests for /api/v1/records endpoints."""

from app.models.models import RoleEnum
from app.tests.conftest import auth_header, create_test_user


SAMPLE_RECORD = {
    "amount": 1500.50,
    "type": "income",
    "category": "Salary",
    "date": "2026-03-15T00:00:00Z",
    "description": "March salary",
}


def test_create_record_admin(client, db):
    _, token = create_test_user(db, username="recadmin", email="recadmin@ex.com", role=RoleEnum.ADMIN)
    resp = client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    assert resp.status_code == 201
    data = resp.json()
    assert data["amount"] == "1500.50"
    assert data["category"] == "Salary"


def test_create_record_viewer_forbidden(client, db):
    _, token = create_test_user(db, role=RoleEnum.VIEWER)
    resp = client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    assert resp.status_code == 403


def test_create_record_analyst_forbidden(client, db):
    _, token = create_test_user(db, role=RoleEnum.ANALYST)
    resp = client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    assert resp.status_code == 403


def test_list_records_any_role(client, db):
    admin, admin_token = create_test_user(db, username="la", email="la@ex.com", role=RoleEnum.ADMIN)
    client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(admin_token))
    # Viewer should be able to list
    _, viewer_token = create_test_user(db, username="lv", email="lv@ex.com", role=RoleEnum.VIEWER)
    resp = client.get("/api/v1/records", headers=auth_header(viewer_token))
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


def test_list_records_filter_type(client, db):
    _, token = create_test_user(db, username="ft", email="ft@ex.com", role=RoleEnum.ADMIN)
    client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    client.post("/api/v1/records", json={
        **SAMPLE_RECORD, "type": "expense", "category": "Rent", "amount": 800,
    }, headers=auth_header(token))
    resp = client.get("/api/v1/records?type=expense", headers=auth_header(token))
    assert resp.status_code == 200
    for rec in resp.json()["records"]:
        assert rec["type"] == "expense"


def test_update_record_admin(client, db):
    _, token = create_test_user(db, username="ua", email="ua@ex.com", role=RoleEnum.ADMIN)
    create_resp = client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    rec_id = create_resp.json()["id"]
    resp = client.put(
        f"/api/v1/records/{rec_id}",
        json={"amount": 2000.00, "description": "Updated salary"},
        headers=auth_header(token),
    )
    assert resp.status_code == 200
    assert resp.json()["amount"] == "2000.00"


def test_delete_record_admin(client, db):
    _, token = create_test_user(db, username="da", email="da@ex.com", role=RoleEnum.ADMIN)
    create_resp = client.post("/api/v1/records", json=SAMPLE_RECORD, headers=auth_header(token))
    rec_id = create_resp.json()["id"]
    del_resp = client.delete(f"/api/v1/records/{rec_id}", headers=auth_header(token))
    assert del_resp.status_code == 204
    get_resp = client.get(f"/api/v1/records/{rec_id}", headers=auth_header(token))
    assert get_resp.status_code == 404


def test_create_record_invalid_amount(client, db):
    _, token = create_test_user(db, username="inv", email="inv@ex.com", role=RoleEnum.ADMIN)
    resp = client.post("/api/v1/records", json={
        **SAMPLE_RECORD, "amount": -100,
    }, headers=auth_header(token))
    assert resp.status_code == 422


def test_get_nonexistent_record(client, db):
    _, token = create_test_user(db, username="ne", email="ne@ex.com", role=RoleEnum.ADMIN)
    resp = client.get("/api/v1/records/99999", headers=auth_header(token))
    assert resp.status_code == 404
