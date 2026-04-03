"""Tests for /api/v1/users endpoints."""

from app.models.models import RoleEnum
from app.tests.conftest import auth_header, create_test_user


def test_get_me(client, db):
    _, token = create_test_user(db)
    resp = client.get("/api/v1/users/me", headers=auth_header(token))
    assert resp.status_code == 200
    assert resp.json()["username"] == "testuser"


def test_get_me_no_token(client, db):
    resp = client.get("/api/v1/users/me")
    assert resp.status_code == 401


def test_list_users_admin(client, db):
    _, admin_token = create_test_user(db, username="admin1", email="admin@ex.com", role=RoleEnum.ADMIN)
    create_test_user(db, username="viewer1", email="viewer@ex.com", role=RoleEnum.VIEWER)
    resp = client.get("/api/v1/users", headers=auth_header(admin_token))
    assert resp.status_code == 200
    assert resp.json()["total"] >= 2


def test_list_users_viewer_forbidden(client, db):
    _, viewer_token = create_test_user(db, role=RoleEnum.VIEWER)
    resp = client.get("/api/v1/users", headers=auth_header(viewer_token))
    assert resp.status_code == 403


def test_update_user_admin(client, db):
    admin, admin_token = create_test_user(db, username="admin2", email="admin2@ex.com", role=RoleEnum.ADMIN)
    target, _ = create_test_user(db, username="target", email="target@ex.com", role=RoleEnum.VIEWER)
    resp = client.put(
        f"/api/v1/users/{target.id}",
        json={"role": "analyst", "full_name": "Promoted User"},
        headers=auth_header(admin_token),
    )
    assert resp.status_code == 200
    assert resp.json()["role"] == "analyst"
    assert resp.json()["full_name"] == "Promoted User"


def test_delete_user_soft_delete(client, db):
    _, admin_token = create_test_user(db, username="admin3", email="admin3@ex.com", role=RoleEnum.ADMIN)
    target, _ = create_test_user(db, username="todelete", email="del@ex.com")
    resp = client.delete(f"/api/v1/users/{target.id}", headers=auth_header(admin_token))
    assert resp.status_code == 204
    # Verify the user is no longer retrievable
    resp2 = client.get(f"/api/v1/users/{target.id}", headers=auth_header(admin_token))
    assert resp2.status_code == 404
