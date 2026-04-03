"""
Financial record endpoints.

Access rules:
  • GET    /records      → Viewer, Analyst, Admin
  • GET    /records/{id} → Viewer, Analyst, Admin
  • POST   /records      → Admin only
  • PUT    /records/{id} → Admin only
  • DELETE /records/{id} → Admin only
"""

from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.middleware.auth import get_current_user, require_role
from app.models.models import RecordTypeEnum, RoleEnum, User
from app.schemas.record import (
    RecordCreate,
    RecordFilter,
    RecordListResponse,
    RecordResponse,
    RecordUpdate,
)
from app.services.record_service import RecordService

router = APIRouter(prefix="/records", tags=["Financial Records"])


@router.get(
    "",
    response_model=RecordListResponse,
    summary="List financial records with filtering, sorting & pagination",
)
def list_records(
    type: RecordTypeEnum | None = Query(None),
    category: str | None = Query(None, max_length=100),
    date_from: datetime | None = Query(None),
    date_to: datetime | None = Query(None),
    amount_min: Decimal | None = Query(None, ge=0),
    amount_max: Decimal | None = Query(None, ge=0),
    search: str | None = Query(None, max_length=200),
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    sort_by: str = Query("date", pattern=r"^(date|amount|category|created_at)$"),
    sort_order: str = Query("desc", pattern=r"^(asc|desc)$"),
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),  # any authenticated user can read
):
    filters = RecordFilter(
        type=type,
        category=category,
        date_from=date_from,
        date_to=date_to,
        amount_min=amount_min,
        amount_max=amount_max,
        search=search,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    records, total = RecordService.list_records(db, filters)
    return RecordListResponse(
        records=[RecordResponse.model_validate(r) for r in records],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Get a financial record by ID",
)
def get_record(
    record_id: int,
    db: Session = Depends(get_db),
    _user: User = Depends(get_current_user),
):
    return RecordService.get_by_id(db, record_id)


@router.post(
    "",
    response_model=RecordResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a financial record (Admin)",
)
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    return RecordService.create_record(db, payload, admin.id)


@router.put(
    "/{record_id}",
    response_model=RecordResponse,
    summary="Update a financial record (Admin)",
)
def update_record(
    record_id: int,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    return RecordService.update_record(db, record_id, payload)


@router.delete(
    "/{record_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Soft-delete a financial record (Admin)",
)
def delete_record(
    record_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role(RoleEnum.ADMIN)),
):
    RecordService.delete_record(db, record_id)
