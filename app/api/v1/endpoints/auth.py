"""
Authentication endpoints: register and login.
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    description="Create a new user account. Defaults to 'viewer' role.",
)
def register(payload: UserCreate, db: Session = Depends(get_db)):
    return UserService.create_user(db, payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate and obtain JWT",
    description="Validate credentials and return a Bearer token for subsequent requests.",
)
def login(payload: UserLogin, db: Session = Depends(get_db)):
    user, token = UserService.authenticate(db, payload)
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))
