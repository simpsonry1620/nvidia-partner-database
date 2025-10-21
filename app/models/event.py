from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, CheckConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import EventType


class Event(Base):
    """
    NVIDIA Event Model
    
    Stores information about NVIDIA events, conferences, workshops, and webinars.
    
    Relationships:
    - One-to-many with event_attendance (attendance tracking)
    
    Business Rules:
    - Only name, event_type, start_date, and end_date are required
    - start_date must be before end_date (validated at application level)
    - event_code must be unique if provided
    - All location fields are optional (supports both virtual and physical events)
    - is_virtual defaults to False
    """
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Core event information
    name = Column(String(255), nullable=False, index=True)  # Event name (REQUIRED)
    event_code = Column(String(100), unique=True, nullable=True, index=True)  # Unique event code (e.g., "GTC2025")
    description = Column(Text, nullable=True)  # Event description
    event_type = Column(Enum(EventType), nullable=False, index=True)  # Event type (REQUIRED)
    
    # Date and time
    start_date = Column(DateTime, nullable=False, index=True)  # Event start date (REQUIRED)
    end_date = Column(DateTime, nullable=False)  # Event end date (REQUIRED)
    
    # Location information (all optional)
    location = Column(String(255), nullable=True)  # Physical location description
    venue = Column(String(255), nullable=True)  # Venue name
    city = Column(String(100), nullable=True)  # City
    state = Column(String(100), nullable=True)  # State/Province
    country = Column(String(100), nullable=True)  # Country
    
    # Virtual event flag
    is_virtual = Column(Boolean, nullable=False, default=False)  # Whether event is virtual/online
    
    # Attendance metrics (optional)
    expected_attendees = Column(Integer, nullable=True)  # Expected number of attendees
    actual_attendees = Column(Integer, nullable=True)  # Actual number of attendees
    
    # URLs (optional)
    website_url = Column(String(500), nullable=True)  # Event website URL
    registration_url = Column(String(500), nullable=True)  # Registration page URL
    
    # Relationships
    attendances = relationship('EventAttendance', back_populates='event', cascade='all, delete-orphan')
    
    # Metadata (per schema standards)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)  # Soft delete flag
    
    # Add check constraint for date validation (enforced at database level)
    __table_args__ = (
        CheckConstraint('start_date < end_date', name='check_event_dates'),
    )
    
    def __repr__(self):
        return f"<Event(id={self.id}, name='{self.name}', event_type='{self.event_type}')>"

