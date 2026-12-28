from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import current_member, get_current_user, require_roles
from app.models import Attendance, Event, Member, User
from app.schemas import AttendanceIn, AttendanceOut, EventIn, EventOut
from app.services.events import event_or_404

router = APIRouter(prefix="/events", tags=["events"])


@router.get("", response_model=list[EventOut])
def events(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return db.scalars(select(Event).order_by(Event.event_date, Event.start_time, Event.id)).all()


@router.post("", response_model=EventOut, status_code=201)
def create_event(
    data: EventIn,
    db: Session = Depends(get_db),
    user: User = Depends(require_roles("producer", "artist")),
):
    event = Event(**data.model_dump(), created_by=user.id)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@router.get("/{event_id}", response_model=EventOut)
def get_event(event_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return event_or_404(db, event_id)


@router.patch("/{event_id}", response_model=EventOut)
def update_event(
    event_id: int,
    data: EventIn,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("producer", "artist")),
):
    event = event_or_404(db, event_id)
    for key, value in data.model_dump().items():
        setattr(event, key, value)
    db.commit()
    db.refresh(event)
    return event


@router.delete("/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("producer", "artist")),
):
    db.delete(event_or_404(db, event_id))
    db.commit()


@router.get("/{event_id}/attendance", response_model=list[AttendanceOut])
def event_attendance(
    event_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles("producer", "artist")),
):
    event_or_404(db, event_id)
    members = db.scalars(select(Member).where(Member.active.is_(True)).order_by(Member.full_name)).all()
    attendance = {
        row.member_id: row.status
        for row in db.scalars(select(Attendance).where(Attendance.event_id == event_id)).all()
    }
    return [
        AttendanceOut(
            member_id=m.id,
            full_name=m.full_name,
            instrument=m.instrument,
            role=m.role,
            status=attendance.get(m.id, "pending"),
        )
        for m in members
    ]


@router.put("/{event_id}/attendance/me")
def set_my_attendance(
    event_id: int,
    data: AttendanceIn,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Confirmação de presença do próprio integrante (uma por evento/integrante)."""
    event_or_404(db, event_id)
    member_id = current_member(user)
    row = db.scalar(select(Attendance).where(Attendance.event_id == event_id, Attendance.member_id == member_id))
    if row is None:
        row = Attendance(event_id=event_id, member_id=member_id, status=data.status)
        db.add(row)
    else:
        row.status = data.status
    db.commit()
    return {"event_id": event_id, "member_id": member_id, "status": data.status}


@router.get("/{event_id}/attendance/me")
def my_attendance(event_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    event_or_404(db, event_id)
    member_id = current_member(user)
    row = db.scalar(select(Attendance).where(Attendance.event_id == event_id, Attendance.member_id == member_id))
    return {"event_id": event_id, "member_id": member_id, "status": row.status if row else "pending"}
