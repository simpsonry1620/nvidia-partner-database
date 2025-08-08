from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String, Enum
from sqlalchemy.sql import func
from app.db.database import Base
from app.models.enums import SoftwareUsageLevel


class CustomerSoftware(Base):
    __tablename__ = "customer_software"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    software_id = Column(Integer, ForeignKey("software_stack.id"), nullable=False)
    usage_level = Column(Enum(SoftwareUsageLevel))
    notes = Column(String(500))  # Additional notes about usage
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<CustomerSoftware(customer_id={self.customer_id}, software_id={self.software_id})>"
