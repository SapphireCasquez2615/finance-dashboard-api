"""
Service layer for Dashboard aggregation queries.

All summaries exclude soft-deleted records and use SQL-level aggregation
for efficiency rather than loading all rows into Python.
"""

from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import case, func, extract
from sqlalchemy.orm import Session

from app.models.models import FinancialRecord, RecordTypeEnum
from app.schemas.dashboard import (
    CategoryTotal,
    DashboardSummary,
    MonthlyTrend,
    RecentActivity,
)


class DashboardService:

    @staticmethod
    def get_summary(
        db: Session,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> DashboardSummary:
        """Build a full dashboard summary with totals, category breakdowns,
        monthly trends, and recent activity."""

        base = db.query(FinancialRecord).filter(FinancialRecord.deleted_at.is_(None))
        if date_from:
            base = base.filter(FinancialRecord.date >= date_from)
        if date_to:
            base = base.filter(FinancialRecord.date <= date_to)

        # ── Totals ────────────────────────────────────────────
        totals = base.with_entities(
            func.coalesce(
                func.sum(case(
                    (FinancialRecord.type == RecordTypeEnum.INCOME, FinancialRecord.amount),
                    else_=0,
                )),
                0,
            ).label("total_income"),
            func.coalesce(
                func.sum(case(
                    (FinancialRecord.type == RecordTypeEnum.EXPENSE, FinancialRecord.amount),
                    else_=0,
                )),
                0,
            ).label("total_expenses"),
            func.count(FinancialRecord.id).label("record_count"),
        ).first()

        total_income = Decimal(str(totals.total_income))
        total_expenses = Decimal(str(totals.total_expenses))

        # ── Category-wise totals ──────────────────────────────
        cat_rows = (
            base.with_entities(
                FinancialRecord.category,
                func.sum(FinancialRecord.amount).label("total"),
                func.count(FinancialRecord.id).label("count"),
            )
            .group_by(FinancialRecord.category)
            .order_by(func.sum(FinancialRecord.amount).desc())
            .all()
        )
        category_totals = [
            CategoryTotal(category=r.category, total=Decimal(str(r.total)), count=r.count)
            for r in cat_rows
        ]

        # ── Monthly trends (last 12 months) ──────────────────
        trend_rows = (
            base.with_entities(
                func.strftime("%Y-%m", FinancialRecord.date).label("month"),
                func.sum(case(
                    (FinancialRecord.type == RecordTypeEnum.INCOME, FinancialRecord.amount),
                    else_=0,
                )).label("income"),
                func.sum(case(
                    (FinancialRecord.type == RecordTypeEnum.EXPENSE, FinancialRecord.amount),
                    else_=0,
                )).label("expense"),
            )
            .group_by("month")
            .order_by("month")
            .all()
        )
        monthly_trends = [
            MonthlyTrend(
                month=r.month,
                income=Decimal(str(r.income)),
                expense=Decimal(str(r.expense)),
                net=Decimal(str(r.income)) - Decimal(str(r.expense)),
            )
            for r in trend_rows
        ]

        # ── Recent activity (last 10) ────────────────────────
        recent = (
            base
            .order_by(FinancialRecord.date.desc())
            .limit(10)
            .all()
        )
        recent_activity = [
            RecentActivity(
                id=r.id,
                amount=r.amount,
                type=r.type,
                category=r.category,
                date=r.date,
                description=r.description,
            )
            for r in recent
        ]

        return DashboardSummary(
            total_income=total_income,
            total_expenses=total_expenses,
            net_balance=total_income - total_expenses,
            record_count=totals.record_count,
            category_totals=category_totals,
            monthly_trends=monthly_trends,
            recent_activity=recent_activity,
        )
