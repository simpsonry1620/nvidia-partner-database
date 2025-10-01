from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import AccountManagerRole


class AccountManager(Base):
    """
    Account Manager Model
    
    Stores information about NVIDIA account managers who can subscribe to reports.
    Account managers are responsible for managing relationships with partners and customers.
    
    Authentication: Account managers who need to log in to the web portal will have a 
    linked user record in the users table (via users.account_manager_id foreign key).
    
    Relationships:
    - One-to-one with users (optional, via users.account_manager_id foreign key)
    - One-to-many with subscriptions (account managers can have multiple report subscriptions)
    - Many-to-many with partners (through account_manager_partners)
    - Many-to-many with customers (through account_manager_customers)
    
    Business Rules:
    - Name is required
    - Email removed - authentication handled via users table
    - Each account manager can be assigned to multiple partners and customers
    - Account managers can subscribe to different types of reports
    - Role determines business responsibilities and report permissions
    """
    __tablename__ = "account_managers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    # email removed - authentication handled in users table
    phone = Column(String(50))
    
    # Account manager specific fields
    role = Column(Enum(AccountManagerRole), nullable=False)
    territory = Column(String(255))  # Geographic territory or market segment
    manager_since = Column(DateTime)  # When they became an account manager
    
    # Contact information
    office_location = Column(String(255))
    timezone = Column(String(50))
    
    # Performance metrics
    total_partners_managed = Column(Integer, default=0)
    total_customers_managed = Column(Integer, default=0)
    
    # Preferences and settings
    preferred_report_frequency = Column(String(50), default="Monthly")
    notification_preferences = Column(Text)  # JSON string for notification settings
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="account_manager")
    managed_partners = relationship("AccountManagerPartner", back_populates="account_manager")
    managed_customers = relationship("AccountManagerCustomer", back_populates="account_manager")
    
    def __repr__(self):
        return f"<AccountManager(id={self.id}, name='{self.name}', role='{self.role}')>"
