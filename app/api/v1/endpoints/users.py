"""
User management endpoints.

Access rules:
  • GET  /users        → Admin only
  • GET  /users/me     → Any authenticated user
  • GET  /users/{id}   → Admin only
  • PUT  /users/{id}   → Admin only
  • DELETE /users/{id} → Admin only
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role
from app.models.models import RoleEnum, User
from app.schemas.user import UserListResponse, UserResponse, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user profile",
)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get(
    "",
    response_model=UserListResponse,
    summary="List all users (Admin)",
)
def list_users(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: str | None = Query(None, max_length=200),
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    users, total = UserService.list_users(db, page, per_page, search)
    return UserListResponse(
        users=[UserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID (Admin)",
)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    return UserService.get_by_id(db, user_id)


@router.put(
    "/{user_id}",
    response_model=UserResponse,
    summary="Update a user (Admin)",
    description="Admin can update user details including role and active status.",
)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    return UserService.update_user(db, user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a user (Admin)",
)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    UserService.delete_user(db, user_id)
