from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.sql import func
from app.db.database import Base


class Competency(Base):
    """
    NVIDIA Competency Model
    
    Defines NVIDIA competency areas that partners can specialize in.
    These competencies represent key NVIDIA technology areas and solutions.
    
    Predefined competencies include:
    - Visualization, Compute, NVIDIA Technologies
    - Embedded Compute, Networking, DGX AI Compute Systems
    - NVIDIA AI, DGX Cloud, NVIDIA Omniverse, NVIDIA Virtual Desktops
    
    Relationships:
    - One-to-many with partner_competencies (partner competency levels)
    """
    __tablename__ = "competencies"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(500))
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Competency(id={self.id}, name='{self.name}')>"
