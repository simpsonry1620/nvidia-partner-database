from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String, Enum
from sqlalchemy.sql import func
from app.db.database import Base
from app.models.enums import SoftwareUsageLevel


class PartnerSoftware(Base):
    __tablename__ = "partner_software"
    
    id = Column(Integer, primary_key=True, index=True)
    partner_id = Column(Integer, ForeignKey("partners.id"), nullable=False)
    software_id = Column(Integer, ForeignKey("software_stack.id"), nullable=False)
    usage_level = Column(Enum(SoftwareUsageLevel))
    notes = Column(String(500))  # Additional notes about usage
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<PartnerSoftware(partner_id={self.partner_id}, software_id={self.software_id})>"
