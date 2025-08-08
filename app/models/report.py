from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import ReportType


class Report(Base):
    """
    Report Model
    
    Defines different types of reports that account managers can subscribe to.
    Each report type has specific parameters and filters that can be applied.
    
    Relationships:
    - One-to-many with subscriptions (reports can have multiple subscribers)
    
    Business Rules:
    - Each report type has specific parameters and filters
    - Reports can be filtered by partners, customers, industries, etc.
    - Report parameters are stored as JSON for flexibility
    """
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, unique=True)
    report_type = Column(Enum(ReportType), nullable=False)
    description = Column(Text)
    
    # Report configuration
    parameters = Column(JSON)  # JSON object with report parameters and filters
    default_frequency = Column(String(50), default="Monthly")
    
    # Report metadata
    category = Column(String(100))  # e.g., "Performance", "Analytics", "Growth"
    complexity_level = Column(String(50))  # e.g., "Basic", "Advanced", "Expert"
    
    # Access control
    requires_special_permission = Column(Boolean, default=False)
    max_subscribers = Column(Integer)  # Optional limit on number of subscribers
    
    # Report generation settings
    estimated_generation_time = Column(Integer)  # in seconds
    output_formats = Column(JSON)  # ["PDF", "Excel", "CSV"]
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="report")
    
    def __repr__(self):
        return f"<Report(id={self.id}, name='{self.name}', type='{self.report_type}')>"
