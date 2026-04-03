"""
Service layer for Financial Record operations.
"""

from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from app.models.models import FinancialRecord
from app.schemas.record import RecordCreate, RecordFilter, RecordUpdate


class RecordService:

    # ── Create ────────────────────────────────────────────────

    @staticmethod
    def create_record(db: Session, payload: RecordCreate, user_id: int) -> FinancialRecord:
        record = FinancialRecord(
            amount=payload.amount,
            type=payload.type,
            category=payload.category,
            date=payload.date,
            description=payload.description,
            created_by=user_id,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    # ── Read ──────────────────────────────────────────────────

    @staticmethod
    def get_by_id(db: Session, record_id: int) -> FinancialRecord:
        record = (
            db.query(FinancialRecord)
            .filter(FinancialRecord.id == record_id, FinancialRecord.deleted_at.is_(None))
            .first()
        )
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Record not found.")
        return record

    @staticmethod
    def list_records(
        db: Session,
        filters: RecordFilter,
    ) -> tuple[list[FinancialRecord], int]:
        query = db.query(FinancialRecord).filter(FinancialRecord.deleted_at.is_(None))

        # Apply filters
        if filters.type:
            query = query.filter(FinancialRecord.type == filters.type)
        if filters.category:
            query = query.filter(FinancialRecord.category.ilike(f"%{filters.category}%"))
        if filters.date_from:
            query = query.filter(FinancialRecord.date >= filters.date_from)
        if filters.date_to:
            query = query.filter(FinancialRecord.date <= filters.date_to)
        if filters.amount_min is not None:
            query = query.filter(FinancialRecord.amount >= filters.amount_min)
        if filters.amount_max is not None:
            query = query.filter(FinancialRecord.amount <= filters.amount_max)
        if filters.search:
            pattern = f"%{filters.search}%"
            query = query.filter(
                (FinancialRecord.description.ilike(pattern))
                | (FinancialRecord.category.ilike(pattern))
            )

        total = query.count()

        # Sorting
        sort_col = getattr(FinancialRecord, filters.sort_by, FinancialRecord.date)
        order_fn = desc if filters.sort_order == "desc" else asc
        query = query.order_by(order_fn(sort_col))

        # Pagination
        records = (
            query
            .offset((filters.page - 1) * filters.per_page)
            .limit(filters.per_page)
            .all()
        )
        return records, total

    # ── Update ────────────────────────────────────────────────

    @staticmethod
    def update_record(db: Session, record_id: int, payload: RecordUpdate) -> FinancialRecord:
        record = RecordService.get_by_id(db, record_id)
        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(record, field, value)
        db.commit()
        db.refresh(record)
        return record

    # ── Soft-delete ───────────────────────────────────────────

    @staticmethod
    def delete_record(db: Session, record_id: int) -> None:
        record = RecordService.get_by_id(db, record_id)
        record.deleted_at = datetime.now(timezone.utc)
        db.commit()
