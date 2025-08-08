from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, Enum
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
from app.db.database import Base
from app.models.enums import PartnerType, PartnerTier


class Partner(Base):
    """
    NVIDIA Partner Model
    
    Stores comprehensive information about NVIDIA partners including:
    - Contact and company information
    - Partner type and tier classification
    - Business metrics (revenue, employees, developers)
    - Growth metrics (CAGR)
    - Industry focus and specializations
    
    Relationships:
    - One-to-many with partner_competencies (competency levels)
    - One-to-many with partner_software (software usage)
    
    Business Rules:
    - Email addresses must be unique
    - Revenue fields in USD (millions)
    - CAGR values as percentages (e.g., 15.5 for 15.5%)
    """
    __tablename__ = "partners"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    company_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True)
    phone = Column(String(50))
    website = Column(String(255))
    address = Column(Text)
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100))
    postal_code = Column(String(20))
    
    # Partner specific fields
    partner_type = Column(Enum(PartnerType))
    partner_tier = Column(Enum(PartnerTier))
    partner_since = Column(DateTime)
    specializations = Column(ARRAY(String))  # Array of technology specializations
    
    # Business information
    total_revenue = Column(Float)  # Total company revenue
    nvidia_revenue = Column(Float)  # Revenue from NVIDIA business
    employee_count = Column(Integer)  # Total employees
    developer_count = Column(Integer)  # Total developers
    nvidia_developers = Column(Integer)  # Developers working on NVIDIA solutions
    cagr = Column(Float)  # Company CAGR
    nvidia_cagr = Column(Float)  # NVIDIA business CAGR
    top_government_customers = Column(ARRAY(String))  # Top 3 government customers
    primary_industries = Column(ARRAY(String))
    
    # Vector embedding for similarity search
    # embedding = Column(Vector(1536))  # OpenAI embedding dimension - commented out for testing
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Partner(id={self.id}, name='{self.name}', company='{self.company_name}')>"
