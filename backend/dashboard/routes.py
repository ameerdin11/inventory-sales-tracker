from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user
from auth.models import User
from config.database import get_db
from dashboard.schemas import DashboardResponse
from dashboard.services import get_dashboard_data

router = APIRouter(prefix="/dashboard", tags=["Dashboard and Reports"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_dashboard_data(current_user.id, db)