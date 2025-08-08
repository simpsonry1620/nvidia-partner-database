from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean, String, Enum
from sqlalchemy.sql import func
from app.db.database import Base
from app.models.enums import CompetencyLevel


class PartnerCompetency(Base):
    __tablename__ = "partner_competencies"
    
    id = Column(Integer, primary_key=True, index=True)
    partner_id = Column(Integer, ForeignKey("partners.id"), nullable=False)
    competency_id = Column(Integer, ForeignKey("competencies.id"), nullable=False)
    level = Column(Enum(CompetencyLevel))
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<PartnerCompetency(partner_id={self.partner_id}, competency_id={self.competency_id})>"
