from datetime import date

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Attendance, Event, Member, User
from app.schemas import DashboardOut

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard", response_model=DashboardOut)
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    member_count = db.scalar(select(func.count(Member.id)).where(Member.active.is_(True))) or 0
    next_event = db.scalar(
        select(Event).where(Event.event_date >= date.today()).order_by(Event.event_date, Event.start_time).limit(1)
    )
    counts = {"going": 0, "unavailable": 0, "pending": 0}
    my_status = None
    if next_event:
        rows = db.scalars(select(Attendance).where(Attendance.event_id == next_event.id)).all()
        counts["going"] = sum(row.status == "going" for row in rows)
        counts["unavailable"] = sum(row.status == "unavailable" for row in rows)
        counts["pending"] = max(member_count - counts["going"] - counts["unavailable"], 0)
        if user.member:
            my_status = next((row.status for row in rows if row.member_id == user.member.id), "pending")
    return DashboardOut(
        member_count=member_count,
        next_event=next_event,
        confirmations=counts,
        my_status=my_status,
    )
