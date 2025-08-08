from sqlalchemy import Column, Integer, String, Boolean, Text
from sqlalchemy.sql import func
from app.db.database import Base


class SoftwareStack(Base):
    """
    NVIDIA Software Stack Model
    
    Defines NVIDIA software components for tracking usage by partners and customers.
    This includes SDKs, frameworks, tools, and platforms.
    
    Categories may include:
    - AI/ML frameworks (TensorRT, cuDNN, etc.)
    - Development tools (CUDA, etc.)
    - Cloud platforms (NGC, etc.)
    - Visualization tools (Omniverse, etc.)
    
    Relationships:
    - One-to-many with partner_software (partner software usage)
    - One-to-many with customer_software (customer software usage)
    """
    __tablename__ = "software_stack"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    category = Column(String(100))  # e.g., "AI/ML", "Graphics", "Compute", "Cloud"
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<SoftwareStack(id={self.id}, name='{self.name}', category='{self.category}')>"
