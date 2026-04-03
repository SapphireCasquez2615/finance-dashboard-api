"""
Service layer for User operations.

Keeps business logic out of route handlers for testability and reuse.
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password, create_access_token
from app.models.models import User, RoleEnum
from app.schemas.user import UserCreate, UserUpdate, UserLogin


class UserService:

    # ── Create ────────────────────────────────────────────────

    @staticmethod
    def create_user(db: Session, payload: UserCreate) -> User:
        """Register a new user. Raises 409 on duplicate email/username."""
        if db.query(User).filter(
            (User.email == payload.email) | (User.username == payload.username)
        ).first():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this email or username already exists.",
            )

        user = User(
            email=payload.email,
            username=payload.username,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            role=payload.role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    # ── Auth ──────────────────────────────────────────────────

    @staticmethod
    def authenticate(db: Session, payload: UserLogin) -> tuple[User, str]:
        """Validate credentials and return (user, jwt_token)."""
        user = (
            db.query(User)
            .filter(User.username == payload.username, User.deleted_at.is_(None))
            .first()
        )
        if not user or not verify_password(payload.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
            )
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Account is deactivated. Contact an admin.",
            )
        token = create_access_token({"sub": str(user.id), "role": user.role.value})
        return user, token

    # ── Read ──────────────────────────────────────────────────

    @staticmethod
    def get_by_id(db: Session, user_id: int) -> User:
        user = (
            db.query(User)
            .filter(User.id == user_id, User.deleted_at.is_(None))
            .first()
        )
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")
        return user

    @staticmethod
    def list_users(
        db: Session,
        page: int = 1,
        per_page: int = 20,
        search: str | None = None,
    ) -> tuple[list[User], int]:
        query = db.query(User).filter(User.deleted_at.is_(None))
        if search:
            pattern = f"%{search}%"
            query = query.filter(
                (User.username.ilike(pattern))
                | (User.email.ilike(pattern))
                | (User.full_name.ilike(pattern))
            )
        total = query.count()
        users = (
            query
            .order_by(User.created_at.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
            .all()
        )
        return users, total

    # ── Update ────────────────────────────────────────────────

    @staticmethod
    def update_user(db: Session, user_id: int, payload: UserUpdate) -> User:
        user = UserService.get_by_id(db, user_id)
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(user, field, value)
        db.commit()
        db.refresh(user)
        return user

    # ── Soft-delete ───────────────────────────────────────────

    @staticmethod
    def delete_user(db: Session, user_id: int) -> None:
        user = UserService.get_by_id(db, user_id)
        user.deleted_at = datetime.now(timezone.utc)
        user.is_active = False
        db.commit()
