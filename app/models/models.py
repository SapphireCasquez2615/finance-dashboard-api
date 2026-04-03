"""
SQLAlchemy ORM models.

Design decisions
────────────────
• Roles are stored as an ENUM column on the user table for simplicity.
  A separate roles / permissions table is overkill for three fixed roles.
• Soft-delete is implemented via `deleted_at` timestamps on both tables
  so records are never physically removed and can be audited or restored.
• All monetary amounts are stored as DECIMAL(14, 2) for precision.
"""

import enum
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.db.session import Base


# ── Enums ─────────────────────────────────────────────────────

class RoleEnum(str, enum.Enum):
    VIEWER = "viewer"
    ANALYST = "analyst"
    ADMIN = "admin"


class RecordTypeEnum(str, enum.Enum):
    INCOME = "income"
    EXPENSE = "expense"


# ── Helpers ───────────────────────────────────────────────────

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


# ── User ──────────────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(200), nullable=True)
    role = Column(Enum(RoleEnum), nullable=False, default=RoleEnum.VIEWER)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    records = relationship("FinancialRecord", back_populates="created_by_user", lazy="dynamic")

    def __repr__(self) -> str:
        return f"<User {self.username} ({self.role.value})>"


# ── Financial Record ──────────────────────────────────────────

class FinancialRecord(Base):
    __tablename__ = "financial_records"
    __table_args__ = (
        Index("ix_records_date_type", "date", "type"),
        Index("ix_records_category", "category"),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    amount = Column(Numeric(14, 2), nullable=False)
    type = Column(Enum(RecordTypeEnum), nullable=False)
    category = Column(String(100), nullable=False)
    date = Column(DateTime(timezone=True), nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    created_by_user = relationship("User", back_populates="records")

    def __repr__(self) -> str:
        return f"<Record #{self.id} {self.type.value} {self.amount}>"
