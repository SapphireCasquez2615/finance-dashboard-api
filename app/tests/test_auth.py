"""Tests for /api/v1/auth endpoints."""

from app.tests.conftest import auth_header, create_test_user


def test_register_success(client, db):
    resp = client.post("/api/v1/auth/register", json={
        "email": "new@example.com",
        "username": "newuser",
        "password": "Secure1234",
        "full_name": "New User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "new@example.com"
    assert data["role"] == "viewer"


def test_register_duplicate_email(client, db):
    create_test_user(db, username="existing", email="dup@example.com")
    resp = client.post("/api/v1/auth/register", json={
        "email": "dup@example.com",
        "username": "anotheruser",
        "password": "Secure1234",
    })
    assert resp.status_code == 409


def test_register_weak_password(client, db):
    resp = client.post("/api/v1/auth/register", json={
        "email": "weak@example.com",
        "username": "weakuser",
        "password": "nodigits",
    })
    assert resp.status_code == 422


def test_login_success(client, db):
    create_test_user(db, username="loginuser", email="login@example.com", password="Test1234")
    resp = client.post("/api/v1/auth/login", json={
        "username": "loginuser",
        "password": "Test1234",
    })
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, db):
    create_test_user(db, username="wrongpw", email="wrongpw@example.com")
    resp = client.post("/api/v1/auth/login", json={
        "username": "wrongpw",
        "password": "WrongPassword1",
    })
    assert resp.status_code == 401


def test_login_inactive_user(client, db):
    from app.models.models import User
    user, _ = create_test_user(db, username="inactive", email="inactive@example.com")
    user.is_active = False
    db.commit()
    resp = client.post("/api/v1/auth/login", json={
        "username": "inactive",
        "password": "Test1234",
    })
    assert resp.status_code == 403
