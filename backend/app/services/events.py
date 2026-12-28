from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Event


def event_or_404(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if event is None:
        raise HTTPException(status_code=404, detail="Evento não encontrado")
    return event
