from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import SubscriptionFrequency, SubscriptionStatus


class Subscription(Base):
    """
    Subscription Model
    
    Manages the relationship between account managers and reports they subscribe to.
    Includes filtering capabilities for specific partners, customers, or other criteria.
    
    Relationships:
    - Many-to-one with account_managers (one account manager can have many subscriptions)
    - Many-to-one with reports (one report can have many subscribers)
    
    Business Rules:
    - Each subscription can have specific filters for partners/customers
    - Subscriptions can be paused, cancelled, or expired
    - Filter criteria are stored as JSON for flexibility
    - Last generated date tracks when the report was last created
    """
    __tablename__ = "subscriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    account_manager_id = Column(Integer, ForeignKey("account_managers.id"), nullable=False)
    report_id = Column(Integer, ForeignKey("reports.id"), nullable=False)
    
    # Subscription settings
    frequency = Column(Enum(SubscriptionFrequency), nullable=False, default=SubscriptionFrequency.MONTHLY)
    status = Column(Enum(SubscriptionStatus), nullable=False, default=SubscriptionStatus.ACTIVE)
    
    # Filter criteria (JSON objects for flexibility)
    partner_filters = Column(JSON)  # e.g., {"partner_types": ["SP", "OEM"], "tiers": ["Elite"]}
    customer_filters = Column(JSON)  # e.g., {"industries": ["Healthcare"], "customer_types": ["Enterprise"]}
    competency_filters = Column(JSON)  # e.g., {"competencies": ["AI", "Compute"], "levels": ["Advanced", "Expert"]}
    software_filters = Column(JSON)  # e.g., {"software": ["CUDA", "TensorRT"], "usage_levels": ["Primary"]}
    geographic_filters = Column(JSON)  # e.g., {"countries": ["US", "Canada"], "regions": ["West Coast"]}
    
    # Custom filters
    custom_filters = Column(JSON)  # Additional custom filter criteria
    
    # Delivery settings
    delivery_email = Column(String(255))  # Override account manager email if needed
    delivery_format = Column(String(50), default="PDF")  # PDF, Excel, CSV
    include_attachments = Column(Boolean, default=True)
    
    # Schedule settings
    next_generation_date = Column(DateTime)
    last_generated_date = Column(DateTime)
    last_generated_file_path = Column(String(500))  # Path to last generated report
    
    # Notification settings
    notify_on_generation = Column(Boolean, default=True)
    notify_on_failure = Column(Boolean, default=True)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    account_manager = relationship("AccountManager", back_populates="subscriptions")
    report = relationship("Report", back_populates="subscriptions")
    
    def __repr__(self):
        return f"<Subscription(id={self.id}, account_manager_id={self.account_manager_id}, report_id={self.report_id})>"
