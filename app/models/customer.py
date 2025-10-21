from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import ARRAY
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from app.db.database import Base
from app.models.enums import CustomerType, CompanySize, Industry, PublicSectorSubIndustry


class Customer(Base):
    """
    NVIDIA End Customer Model
    
    Stores information about NVIDIA end customers including:
    - Contact and company information
    - Customer type and industry classification
    - Technology adoption and use cases
    - Business metrics (revenue, employees)
    - NVIDIA product usage and partner relationships
    - Hierarchical customer structure (parent-child relationships)
    
    Relationships:
    - One-to-many with customer_software (software usage)
    - Self-referencing hierarchical relationship (parent_customer ↔ sub_customers)
    - Many-to-one with industry_hierarchies (industry classification)
    
    Business Rules:
    - Only customer name is required - all other fields are optional
    - Email addresses are optional and do not need to be unique
    - Industry classification is optional but recommended for analytics
    - Revenue should be in USD (millions)
    - Parent customers can have multiple sub-customers (e.g., US Navy → San Diego Naval Base)
    - Sub-customers inherit industry classification from parent for analytics
    """
    __tablename__ = "customers"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Core customer information - only name is mandatory
    name = Column(String(255), nullable=False, index=True)  # Customer/Company name (REQUIRED)
    
    # Contact information (all optional)
    email = Column(String(255), nullable=True, index=True)  # Contact email
    phone = Column(String(50), nullable=True)  # Contact phone
    
    # Address information (all optional)
    address = Column(Text, nullable=True)  # Street address
    city = Column(String(100), nullable=True)  # City
    state = Column(String(100), nullable=True)  # State/Province
    country = Column(String(100), nullable=True)  # Country
    website = Column(String(255), nullable=True)  # Company website
    
    # Customer classification (all optional)
    customer_type = Column(Enum(CustomerType), nullable=True)  # Customer type
    
    # NEW: Industry classification via hierarchy (replaces industry and sub_industry)
    industry_hierarchy_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True, index=True)
    
    # LEGACY: Keep for backward compatibility during migration
    industry = Column(Enum(Industry), nullable=True)  # Primary industry (deprecated)
    sub_industry = Column(String(255), nullable=True)  # Sub-industry (deprecated)
    
    # NEW: Canonical name from authoritative source (e.g., Salesforce)
    canonical_name = Column(String(255), nullable=True, index=True)  # Official/primary name from authoritative source
    
    # Business metrics (all optional)
    revenue = Column(Float, nullable=True)  # Annual revenue
    employees = Column(Integer, nullable=True)  # Employee count
    company_size = Column(Enum(CompanySize), nullable=True)  # Size category
    
    # Technology and products (all optional)
    use_cases = Column(ARRAY(String), nullable=True)  # Use cases
    technologies = Column(ARRAY(String), nullable=True)  # Technologies used
    nvidia_products = Column(ARRAY(String), nullable=True)  # NVIDIA products used
    
    # External system links (all optional)
    salesforce_url = Column(String(500), nullable=True)  # Salesforce account URL
    govwin_url = Column(String(500), nullable=True)  # GovWin profile URL
    usaspending_url = Column(String(500), nullable=True)  # USASpending.gov URL
    
    # Relationship tracking (optional)
    partner_referral = Column(String(255), nullable=True)  # Partner who referred them
    customer_since = Column(DateTime, nullable=True)  # When became customer
    
    # Hierarchical customer structure
    parent_customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True)  # Self-referencing foreign key for parent customer
    # Fixed ancestor columns for fast reporting (supports up to 4 levels total)
    hierarchy_level = Column(Integer, nullable=False, default=0, index=True)
    root_customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True, index=True)
    level1_customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True, index=True)
    level2_customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True, index=True)
    level3_customer_id = Column(Integer, ForeignKey('customers.id'), nullable=True, index=True)
    
    # Relationships
    # Note: Self-referencing relationship removed due to multiple foreign key conflicts
    # Use direct queries with parent_customer_id, root_customer_id, etc. for hierarchy operations
    industry_hierarchy = relationship('IndustryHierarchy', backref='customers')
    customer_aliases = relationship('CustomerAlias', backref='customer')
    
    # Vector embedding for similarity search
    # embedding = Column(Vector(1536))  # OpenAI embedding dimension - commented out for testing
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}')>"
