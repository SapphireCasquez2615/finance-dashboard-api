"""
Pydantic schemas for Dashboard summary API responses.
"""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.models import RecordTypeEnum


class CategoryTotal(BaseModel):
    category: str
    total: Decimal
    count: int


class MonthlyTrend(BaseModel):
    month: str  # "YYYY-MM"
    income: Decimal
    expense: Decimal
    net: Decimal


class RecentActivity(BaseModel):
    id: int
    amount: Decimal
    type: RecordTypeEnum
    category: str
    date: datetime
    description: str | None

    model_config = {"from_attributes": True}


class DashboardSummary(BaseModel):
    total_income: Decimal
    total_expenses: Decimal
    net_balance: Decimal
    record_count: int
    category_totals: list[CategoryTotal]
    monthly_trends: list[MonthlyTrend]
    recent_activity: list[RecentActivity]
