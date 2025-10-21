from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import ParticipationType, RegistrationStatus, SponsorshipLevel, BoothSize


class EventAttendance(Base):
    """
    Event Attendance Model
    
    Unified table to track both customer and partner participation in events
    at an organizational level.
    
    Relationships:
    - Many-to-one with events (required)
    - Many-to-one with customers (optional)
    - Many-to-one with partners (optional)
    
    Business Rules:
    - event_id is required (must reference existing event)
    - customer_id and partner_id are both optional (nullable)
    - company_name is always required (for display and fuzzy matching)
    - Supports unlinked companies: import first, link later
    - participation_type and registration_status are required
    - attended should not exceed registered (validated at application level)
    
    Foreign Key Behavior:
    - event_id → events.id: ON DELETE CASCADE (delete event removes attendance)
    - customer_id → customers.id: ON DELETE SET NULL (preserve attendance if customer deleted)
    - partner_id → partners.id: ON DELETE SET NULL (preserve attendance if partner deleted)
    """
    __tablename__ = "event_attendance"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    event_id = Column(Integer, ForeignKey('events.id', ondelete='CASCADE'), nullable=False, index=True)  # Event reference (REQUIRED)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete='SET NULL'), nullable=True, index=True)  # Customer reference (OPTIONAL)
    partner_id = Column(Integer, ForeignKey('partners.id', ondelete='SET NULL'), nullable=True, index=True)  # Partner reference (OPTIONAL)
    
    # Company information
    company_name = Column(String(255), nullable=False, index=True)  # Company/agency name (REQUIRED)
    
    # Participation details
    participation_type = Column(Enum(ParticipationType), nullable=False, index=True)  # How they participated (REQUIRED)
    registration_status = Column(Enum(RegistrationStatus), nullable=False, index=True)  # Registration status (REQUIRED)
    
    # Headcount tracking (optional)
    registered = Column(Integer, nullable=True)  # Number of people registered
    attended = Column(Integer, nullable=True)  # Number of people who attended
    
    # Sponsor-specific fields (optional)
    sponsorship_level = Column(Enum(SponsorshipLevel), nullable=True)  # Sponsorship level if sponsor
    
    # Exhibitor-specific fields (optional)
    booth_number = Column(String(50), nullable=True)  # Booth/stand number
    booth_size = Column(String(50), nullable=True)  # Booth size (e.g., "10x10", "20x20")
    exhibit_category = Column(String(100), nullable=True)  # Category of exhibit
    
    # Session tracking
    sessions_attended = Column(ARRAY(String), nullable=True, default=[])  # Array of session names/IDs
    
    # Meeting tracking
    meetings_scheduled = Column(Integer, nullable=True)  # Number of meetings scheduled
    
    # Additional information
    notes = Column(Text, nullable=True)  # Additional notes
    
    # Relationships
    event = relationship('Event', back_populates='attendances')
    customer = relationship('Customer', backref='event_attendances')
    partner = relationship('Partner', backref='event_attendances')
    
    # Metadata (per schema standards)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), server_default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)  # Soft delete flag
    
    # Define composite and conditional indexes
    __table_args__ = (
        # Composite index for event + customer (only where customer_id is not null)
        Index('ix_event_attendance_event_customer', 'event_id', 'customer_id', 
              postgresql_where=Column('customer_id').isnot(None)),
        # Composite index for event + partner (only where partner_id is not null)
        Index('ix_event_attendance_event_partner', 'event_id', 'partner_id',
              postgresql_where=Column('partner_id').isnot(None)),
    )
    
    def __repr__(self):
        return f"<EventAttendance(id={self.id}, event_id={self.event_id}, company='{self.company_name}')>"

