from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class CustomerAlias(Base):
    """
    Customer Alias Model
    
    Stores alternative names and variations for customer entities, separate from organizational hierarchy.
    
    Relationships:
    - Many-to-one with Customer (multiple aliases per customer)
    
    Business Rules:
    - Only one alias per unique (customer_id, alias_name) combination (enforced by unique constraint)
    - Each customer can have one is_primary=true alias
    - Cascade deletion: when customer is deleted, all aliases are deleted
    - Supports multiple alias types (abbreviation, acronym, alternate_spelling, etc.)
    - Case-insensitive search via LOWER() indexes
    """
    __tablename__ = "customer_aliases"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Foreign key relationship to customer (CASCADE on delete)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete='CASCADE'), nullable=False, index=True)
    
    # Alias information
    alias_name = Column(String(255), nullable=False, index=True)  # Alternative name or variation
    alias_type = Column(String(50), nullable=True, index=True)  # Type of alias (abbreviation, acronym, etc.)
    is_primary = Column(Boolean, default=False, index=True)  # True if most common alternative name
    
    # Additional metadata
    created_by = Column(String(100), nullable=True)  # User who added the alias (email)
    notes = Column(Text, nullable=True)  # Additional context or source information
    
    # Standard metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=False, server_default=func.now())
    is_active = Column(Boolean, default=True, nullable=False)
    
    def __repr__(self):
        return f"<CustomerAlias(id={self.id}, customer_id={self.customer_id}, alias_name='{self.alias_name}')>"
