"""
Shared test fixtures.

Uses an in-memory SQLite database so tests run fast, are isolated,
and don't require MySQL. Each test function gets a fresh DB session
that is rolled back afterwards.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import Base, get_db
from app.main import app
from app.models.models import RoleEnum, User
from app.core.security import hash_password, create_access_token

# ── In-memory SQLite engine for tests ─────────────────────────
TEST_ENGINE = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=TEST_ENGINE)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    """Create all tables before each test and drop them after."""
    Base.metadata.create_all(bind=TEST_ENGINE)
    yield
    Base.metadata.drop_all(bind=TEST_ENGINE)


@pytest.fixture
def db():
    session = TestSession()
    yield session
    session.close()


@pytest.fixture
def client():
    return TestClient(app)


# ── Helper: seed a user and return (user_obj, token) ─────────

def create_test_user(
    db,
    username: str = "testuser",
    email: str = "test@example.com",
    role: RoleEnum = RoleEnum.VIEWER,
    password: str = "Test1234",
) -> tuple[User, str]:
    user = User(
        username=username,
        email=email,
        hashed_password=hash_password(password),
        full_name="Test User",
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": str(user.id), "role": role.value})
    return user, token


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}
