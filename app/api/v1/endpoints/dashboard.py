"""
Dashboard summary endpoint.

Access rules:
  • GET /dashboard/summary → Analyst and Admin only
"""

from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.middleware.auth import require_roles
from app.models.models import RoleEnum, User
from app.schemas.dashboard import DashboardSummary
from app.services.dashboard_service import DashboardService

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get(
    "/summary",
    response_model=DashboardSummary,
    summary="Get aggregated dashboard summary",
    description=(
        "Returns total income, total expenses, net balance, category-wise breakdowns, "
        "monthly trends, and recent activity. Optionally filter by date range. "
        "Accessible by Analysts and Admins."
    ),
)
def get_dashboard_summary(
    date_from: datetime | None = Query(None, description="Start of date range filter"),
    date_to: datetime | None = Query(None, description="End of date range filter"),
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles([RoleEnum.ANALYST, RoleEnum.ADMIN])),
):
    return DashboardService.get_summary(db, date_from, date_to)
