"""
Pydantic schemas for Financial Record request & response bodies.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field, field_validator

from app.models.models import RecordTypeEnum


# ── Request schemas ───────────────────────────────────────────

class RecordCreate(BaseModel):
    amount: Decimal = Field(..., gt=0, max_digits=14, decimal_places=2)
    type: RecordTypeEnum
    category: str = Field(..., min_length=1, max_length=100)
    date: datetime
    description: str | None = Field(None, max_length=1000)

    @field_validator("category")
    @classmethod
    def normalize_category(cls, v: str) -> str:
        return v.strip().title()


class RecordUpdate(BaseModel):
    amount: Decimal | None = Field(None, gt=0, max_digits=14, decimal_places=2)
    type: RecordTypeEnum | None = None
    category: str | None = Field(None, min_length=1, max_length=100)
    date: datetime | None = None
    description: str | None = Field(None, max_length=1000)

    @field_validator("category")
    @classmethod
    def normalize_category(cls, v: str | None) -> str | None:
        return v.strip().title() if v else v


class RecordFilter(BaseModel):
    """Query parameters for filtering records."""
    type: RecordTypeEnum | None = None
    category: str | None = None
    date_from: datetime | None = None
    date_to: datetime | None = None
    amount_min: Decimal | None = Field(None, ge=0)
    amount_max: Decimal | None = Field(None, ge=0)
    search: str | None = Field(None, max_length=200)
    page: int = Field(1, ge=1)
    per_page: int = Field(20, ge=1, le=100)
    sort_by: str = Field("date", pattern=r"^(date|amount|category|created_at)$")
    sort_order: str = Field("desc", pattern=r"^(asc|desc)$")


# ── Response schemas ──────────────────────────────────────────

class RecordResponse(BaseModel):
    id: int
    amount: Decimal
    type: RecordTypeEnum
    category: str
    date: datetime
    description: str | None
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RecordListResponse(BaseModel):
    records: list[RecordResponse]
    total: int
    page: int
    per_page: int
