from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.event_attendance import EventAttendance as EventAttendanceModel
from app.api.schemas import (
    EventAttendanceCreate, EventAttendanceUpdate,
    EventAttendance as EventAttendanceSchema
)


router = APIRouter(prefix="/event-attendance", tags=["event_attendance"])


@router.post("/", response_model=EventAttendanceSchema)
def create_attendance(att: EventAttendanceCreate, db: Session = Depends(get_db)):
    """Create a new attendance record (customer/partner/unlinked)."""
    db_att = EventAttendanceModel(**att.dict())
    db.add(db_att)
    db.commit()
    db.refresh(db_att)
    return db_att


@router.get("/", response_model=List[EventAttendanceSchema])
def list_attendance(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    event_id: Optional[int] = None,
    customer_id: Optional[int] = None,
    partner_id: Optional[int] = None,
    registration_status: Optional[str] = None,
    participation_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List attendance with optional filters for event/customer/partner and status."""
    query = db.query(EventAttendanceModel).filter(EventAttendanceModel.is_active == True)
    if event_id is not None:
        query = query.filter(EventAttendanceModel.event_id == event_id)
    if customer_id is not None:
        query = query.filter(EventAttendanceModel.customer_id == customer_id)
    if partner_id is not None:
        query = query.filter(EventAttendanceModel.partner_id == partner_id)
    if registration_status is not None:
        query = query.filter(EventAttendanceModel.registration_status == registration_status)
    if participation_type is not None:
        query = query.filter(EventAttendanceModel.participation_type == participation_type)
    return query.order_by(EventAttendanceModel.id.desc()).offset(skip).limit(limit).all()


@router.get("/{attendance_id}", response_model=EventAttendanceSchema)
def get_attendance(attendance_id: int, db: Session = Depends(get_db)):
    """Get a single attendance record by id."""
    db_att = db.query(EventAttendanceModel).filter(EventAttendanceModel.id == attendance_id, EventAttendanceModel.is_active == True).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    return db_att


@router.put("/{attendance_id}", response_model=EventAttendanceSchema)
def update_attendance(attendance_id: int, update: EventAttendanceUpdate, db: Session = Depends(get_db)):
    """Replace an attendance record (full update)."""
    db_att = db.query(EventAttendanceModel).filter(EventAttendanceModel.id == attendance_id, EventAttendanceModel.is_active == True).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    for field, value in update.dict(exclude_unset=True).items():
        setattr(db_att, field, value)
    db.commit()
    db.refresh(db_att)
    return db_att


@router.patch("/{attendance_id}", response_model=EventAttendanceSchema)
def patch_attendance(attendance_id: int, update: EventAttendanceUpdate, db: Session = Depends(get_db)):
    """Partially update an attendance record."""
    return update_attendance(attendance_id, update, db)


@router.delete("/{attendance_id}")
def delete_attendance(attendance_id: int, db: Session = Depends(get_db)):
    """Soft delete an attendance record by setting is_active = false."""
    db_att = db.query(EventAttendanceModel).filter(EventAttendanceModel.id == attendance_id, EventAttendanceModel.is_active == True).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    db_att.is_active = False
    db.commit()
    return {"message": "Attendance record deleted successfully"}


@router.get("/unlinked", response_model=List[EventAttendanceSchema])
def list_unlinked(db: Session = Depends(get_db), skip: int = 0, limit: int = 100):
    """List attendance records that are not linked to a customer or partner (for fuzzy matching workflows)."""
    return db.query(EventAttendanceModel).filter(
        EventAttendanceModel.is_active == True,
        EventAttendanceModel.customer_id.is_(None),
        EventAttendanceModel.partner_id.is_(None)
    ).order_by(EventAttendanceModel.company_name.asc()).offset(skip).limit(limit).all()


@router.patch("/{attendance_id}/link-customer", response_model=EventAttendanceSchema)
def link_customer(attendance_id: int, customer_id: int, db: Session = Depends(get_db)):
    """Link an attendance record to a customer by id."""
    db_att = db.query(EventAttendanceModel).filter(EventAttendanceModel.id == attendance_id, EventAttendanceModel.is_active == True).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    db_att.customer_id = customer_id
    db.commit()
    db.refresh(db_att)
    return db_att


@router.patch("/{attendance_id}/link-partner", response_model=EventAttendanceSchema)
def link_partner(attendance_id: int, partner_id: int, db: Session = Depends(get_db)):
    """Link an attendance record to a partner by id."""
    db_att = db.query(EventAttendanceModel).filter(EventAttendanceModel.id == attendance_id, EventAttendanceModel.is_active == True).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    db_att.partner_id = partner_id
    db.commit()
    db.refresh(db_att)
    return db_att


