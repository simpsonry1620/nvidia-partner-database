from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class AccountManagerCustomer(Base):
    """
    Account Manager - Customer Relationship Model
    
    Manages the many-to-many relationship between account managers and customers.
    Each account manager can be assigned to multiple customers, and each customer
    can have multiple account managers.
    
    Relationships:
    - Many-to-one with account_managers
    - Many-to-one with customers
    
    Business Rules:
    - Each relationship can have specific notes and responsibilities
    - Primary flag indicates the main account manager for a customer
    - Assignment date tracks when the relationship was established
    """
    __tablename__ = "account_manager_customers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    account_manager_id = Column(Integer, ForeignKey("account_managers.id"), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    
    # Relationship specific fields
    is_primary = Column(Boolean, default=False)  # Primary account manager for this customer
    assignment_date = Column(DateTime, server_default=func.now())
    responsibilities = Column(Text)  # Specific responsibilities for this customer
    notes = Column(Text)  # Additional notes about the relationship
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    account_manager = relationship("AccountManager", back_populates="managed_customers")
    customer = relationship("Customer")
    
    def __repr__(self):
        return f"<AccountManagerCustomer(account_manager_id={self.account_manager_id}, customer_id={self.customer_id})>"
