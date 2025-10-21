from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.event import Event as EventModel
from app.models.event_attendance import EventAttendance as EventAttendanceModel
from app.api.schemas import EventCreate, EventUpdate, Event as EventSchema
from app.models.enums import ParticipationType


router = APIRouter(prefix="/events", tags=["events"])


@router.post("/", response_model=EventSchema)
def create_event(event: EventCreate, db: Session = Depends(get_db)):
    """Create a new event.

    Notes:
    - Required fields: name, event_type, start_date, end_date
    - Enum casing must match values (e.g., "Conference")
    """
    db_event = EventModel(**event.dict())
    # Ensure updated_at is set to satisfy NOT NULL constraint
    db_event.updated_at = datetime.utcnow()
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event


@router.get("/", response_model=List[EventSchema])
def list_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    event_type: Optional[str] = None,
    upcoming_only: bool = False,
    db: Session = Depends(get_db)
):
    """List events with optional filters and pagination.

    Query Parameters:
    - skip: offset (default 0)
    - limit: page size (default 100)
    - event_type: filter by EventType
    - upcoming_only: only events starting in the future
    """
    query = db.query(EventModel).filter(EventModel.is_active == True)
    if event_type:
        query = query.filter(EventModel.event_type == event_type)
    if upcoming_only:
        query = query.filter(EventModel.start_date >= datetime.utcnow())
    return query.order_by(EventModel.start_date.asc()).offset(skip).limit(limit).all()

@router.get("/upcoming", response_model=List[EventSchema])
def upcoming_events(
    days_ahead: int = Query(365, ge=1, le=3650),
    db: Session = Depends(get_db)
):
    """Get upcoming events within a time horizon.

    Query Parameters:
    - days_ahead: number of days forward to include (default 365)
    """
    now = datetime.utcnow()
    horizon = now + timedelta(days=days_ahead)
    results = db.query(EventModel).filter(
        EventModel.is_active == True,
        EventModel.start_date >= now,
        EventModel.start_date <= horizon
    ).order_by(EventModel.start_date.asc()).all()
    return results


    


@router.get("/{event_id:int}", response_model=EventSchema)
def get_event(event_id: int, db: Session = Depends(get_db)):
    """Get a single event by id."""
    db_event = db.query(EventModel).filter(EventModel.id == event_id, EventModel.is_active == True).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    return db_event


@router.put("/{event_id:int}", response_model=EventSchema)
def update_event(event_id: int, event_update: EventUpdate, db: Session = Depends(get_db)):
    """Replace an event with new data (full update)."""
    db_event = db.query(EventModel).filter(EventModel.id == event_id, EventModel.is_active == True).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    for field, value in event_update.dict(exclude_unset=True).items():
        setattr(db_event, field, value)
    db.commit()
    db.refresh(db_event)
    return db_event


@router.patch("/{event_id:int}", response_model=EventSchema)
def patch_event(event_id: int, event_update: EventUpdate, db: Session = Depends(get_db)):
    """Partially update an event."""
    return update_event(event_id, event_update, db)


@router.delete("/{event_id:int}")
def delete_event(event_id: int, db: Session = Depends(get_db)):
    """Soft delete an event by setting is_active = false."""
    db_event = db.query(EventModel).filter(EventModel.id == event_id, EventModel.is_active == True).first()
    if not db_event:
        raise HTTPException(status_code=404, detail="Event not found")
    db_event.is_active = False
    db.commit()
    return {"message": "Event deleted successfully"}


    


@router.get("/{event_id:int}/attendance")
def list_event_attendance(event_id: int, db: Session = Depends(get_db)):
    """List all attendance records for an event."""
    items = db.query(EventAttendanceModel).filter(
        EventAttendanceModel.is_active == True,
        EventAttendanceModel.event_id == event_id
    ).all()
    return items


@router.get("/{event_id:int}/statistics")
def event_statistics(event_id: int, db: Session = Depends(get_db)):
    """Get aggregated statistics for an event (companies, registered, attended, sponsors, exhibitors)."""
    # Aggregate statistics for an event
    total_companies = db.query(EventAttendanceModel).filter(
        EventAttendanceModel.event_id == event_id,
        EventAttendanceModel.is_active == True
    ).count()
    total_registered = db.query(EventAttendanceModel).with_entities(
        (EventAttendanceModel.registered)
    ).filter(
        EventAttendanceModel.event_id == event_id,
        EventAttendanceModel.is_active == True
    ).all()
    total_attended = db.query(EventAttendanceModel).with_entities(
        (EventAttendanceModel.attended)
    ).filter(
        EventAttendanceModel.event_id == event_id,
        EventAttendanceModel.is_active == True
    ).all()

    sum_registered = sum([r[0] or 0 for r in total_registered])
    sum_attended = sum([a[0] or 0 for a in total_attended])

    sponsors = db.query(EventAttendanceModel).filter(
        EventAttendanceModel.event_id == event_id,
        EventAttendanceModel.participation_type == ParticipationType.SPONSOR,
        EventAttendanceModel.is_active == True
    ).count()
    exhibitors = db.query(EventAttendanceModel).filter(
        EventAttendanceModel.event_id == event_id,
        EventAttendanceModel.participation_type == ParticipationType.EXHIBITOR,
        EventAttendanceModel.is_active == True
    ).count()

    return {
        "event_id": event_id,
        "total_companies": total_companies,
        "total_registered": sum_registered,
        "total_attended": sum_attended,
        "sponsors": sponsors,
        "exhibitors": exhibitors
    }


