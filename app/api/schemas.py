from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field
from app.models.enums import (
    AccountManagerRole, ReportType, SubscriptionFrequency, SubscriptionStatus,
    CustomerType, CompanySize, Industry, IndustryHierarchyLevel
)


# Industry Hierarchy Schemas
class IndustryHierarchyBase(BaseModel):
    name: str
    code: Optional[str] = None
    description: Optional[str] = None
    level: int
    level_name: str
    parent_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_leaf: bool = False


class IndustryHierarchyCreate(IndustryHierarchyBase):
    pass


class IndustryHierarchyUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None
    description: Optional[str] = None
    level: Optional[int] = None
    level_name: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: Optional[int] = None
    is_leaf: Optional[bool] = None


class IndustryHierarchy(IndustryHierarchyBase):
    id: int
    root_id: Optional[int] = None
    level1_id: Optional[int] = None
    level2_id: Optional[int] = None
    level3_id: Optional[int] = None
    level4_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class IndustryHierarchyTree(IndustryHierarchy):
    """Industry hierarchy with nested children for tree display"""
    children: List['IndustryHierarchyTree'] = []
    
    class Config:
        from_attributes = True


class IndustryHierarchyPath(BaseModel):
    """Complete path from root to a specific hierarchy node"""
    id: int
    name: str
    level: int
    level_name: str
    full_path: str
    children_count: int


# Partner Schemas
class PartnerBase(BaseModel):
    name: str
    company_name: str
    email: EmailStr
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    partner_type: Optional[str] = None
    partner_tier: Optional[str] = None
    partner_since: Optional[datetime] = None
    certifications: Optional[List[str]] = None
    specializations: Optional[List[str]] = None
    annual_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    primary_industries: Optional[List[str]] = None


class PartnerCreate(PartnerBase):
    pass


class PartnerUpdate(BaseModel):
    name: Optional[str] = None
    company_name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    website: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    partner_type: Optional[str] = None
    partner_tier: Optional[str] = None
    partner_since: Optional[datetime] = None
    certifications: Optional[List[str]] = None
    specializations: Optional[List[str]] = None
    annual_revenue: Optional[float] = None
    employee_count: Optional[int] = None
    primary_industries: Optional[List[str]] = None


class Partner(PartnerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Customer Schemas
class CustomerBase(BaseModel):
    # Core customer information - only name is mandatory
    name: str  # Customer/Company name (REQUIRED)
    
    # Contact information (all optional)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    
    # Address information (all optional)
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    
    # Customer classification (all optional)
    customer_type: Optional[CustomerType] = None
    industry_hierarchy_id: Optional[int] = None  # NEW: Industry classification via hierarchy
    
    # LEGACY: Keep for backward compatibility during migration
    industry: Optional[Industry] = None
    sub_industry: Optional[str] = None
    
    # Business metrics (all optional)
    revenue: Optional[float] = None
    employees: Optional[int] = None
    company_size: Optional[CompanySize] = None
    
    # Technology and products (all optional)
    use_cases: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    nvidia_products: Optional[List[str]] = None
    
    # External system links (all optional)
    salesforce_url: Optional[str] = None
    govwin_url: Optional[str] = None
    usaspending_url: Optional[str] = None
    
    # Relationship tracking (optional)
    parent_customer_id: Optional[int] = None
    partner_referral: Optional[str] = None
    customer_since: Optional[datetime] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerUpdate(BaseModel):
    # Core customer information
    name: Optional[str] = None
    
    # Contact information
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    
    # Address information
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    
    # Customer classification
    customer_type: Optional[CustomerType] = None
    industry_hierarchy_id: Optional[int] = None  # NEW: Industry classification via hierarchy
    
    # LEGACY: Keep for backward compatibility during migration
    industry: Optional[Industry] = None
    sub_industry: Optional[str] = None
    
    # Business metrics
    revenue: Optional[float] = None
    employees: Optional[int] = None
    company_size: Optional[CompanySize] = None
    
    # Technology and products
    use_cases: Optional[List[str]] = None
    technologies: Optional[List[str]] = None
    nvidia_products: Optional[List[str]] = None
    
    # External system links
    salesforce_url: Optional[str] = None
    govwin_url: Optional[str] = None
    usaspending_url: Optional[str] = None
    
    # Relationship tracking
    parent_customer_id: Optional[int] = None
    partner_referral: Optional[str] = None
    customer_since: Optional[datetime] = None


class Customer(CustomerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool
    # Hierarchy fields (read-only, computed automatically)
    hierarchy_level: int = Field(default=0, description="Depth in hierarchy: 0=root, 1=child, 2=grandchild, 3=great-grandchild")
    root_customer_id: Optional[int] = Field(default=None, description="ID of the top-level ancestor (self for roots)")
    level1_customer_id: Optional[int] = Field(default=None, description="Direct parent ID (null for roots)")
    level2_customer_id: Optional[int] = Field(default=None, description="Grandparent ID (null if not applicable)")
    level3_customer_id: Optional[int] = Field(default=None, description="Great-grandparent ID (null if not applicable)")

    class Config:
        from_attributes = True


# Vector Search Schemas
class VectorSearchRequest(BaseModel):
    query: str
    limit: int = 10
    similarity_threshold: float = 0.7


class VectorSearchResponse(BaseModel):
    results: List[dict]
    total_found: int
    query: str


# Account Manager Schemas
class AccountManagerBase(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    role: AccountManagerRole
    territory: Optional[str] = None
    manager_since: Optional[datetime] = None
    office_location: Optional[str] = None
    timezone: Optional[str] = None
    total_partners_managed: Optional[int] = 0
    total_customers_managed: Optional[int] = 0
    preferred_report_frequency: Optional[str] = "Monthly"
    notification_preferences: Optional[str] = None


class AccountManagerCreate(AccountManagerBase):
    pass


class AccountManagerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    role: Optional[AccountManagerRole] = None
    territory: Optional[str] = None
    manager_since: Optional[datetime] = None
    office_location: Optional[str] = None
    timezone: Optional[str] = None
    total_partners_managed: Optional[int] = None
    total_customers_managed: Optional[int] = None
    preferred_report_frequency: Optional[str] = None
    notification_preferences: Optional[str] = None


class AccountManager(AccountManagerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Report Schemas
class ReportBase(BaseModel):
    name: str
    report_type: ReportType
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    default_frequency: Optional[str] = "Monthly"
    category: Optional[str] = None
    complexity_level: Optional[str] = None
    requires_special_permission: Optional[bool] = False
    max_subscribers: Optional[int] = None
    estimated_generation_time: Optional[int] = None
    output_formats: Optional[List[str]] = None


class ReportCreate(ReportBase):
    pass


class ReportUpdate(BaseModel):
    name: Optional[str] = None
    report_type: Optional[ReportType] = None
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    default_frequency: Optional[str] = None
    category: Optional[str] = None
    complexity_level: Optional[str] = None
    requires_special_permission: Optional[bool] = None
    max_subscribers: Optional[int] = None
    estimated_generation_time: Optional[int] = None
    output_formats: Optional[List[str]] = None


class Report(ReportBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Subscription Schemas
class SubscriptionBase(BaseModel):
    account_manager_id: int
    report_id: int
    frequency: SubscriptionFrequency
    status: SubscriptionStatus = SubscriptionStatus.ACTIVE
    partner_filters: Optional[Dict[str, Any]] = None
    customer_filters: Optional[Dict[str, Any]] = None
    competency_filters: Optional[Dict[str, Any]] = None
    software_filters: Optional[Dict[str, Any]] = None
    geographic_filters: Optional[Dict[str, Any]] = None
    custom_filters: Optional[Dict[str, Any]] = None
    delivery_email: Optional[str] = None
    delivery_format: Optional[str] = "PDF"
    include_attachments: Optional[bool] = True
    notify_on_generation: Optional[bool] = True
    notify_on_failure: Optional[bool] = True


class SubscriptionCreate(SubscriptionBase):
    pass


class SubscriptionUpdate(BaseModel):
    frequency: Optional[SubscriptionFrequency] = None
    status: Optional[SubscriptionStatus] = None
    partner_filters: Optional[Dict[str, Any]] = None
    customer_filters: Optional[Dict[str, Any]] = None
    competency_filters: Optional[Dict[str, Any]] = None
    software_filters: Optional[Dict[str, Any]] = None
    geographic_filters: Optional[Dict[str, Any]] = None
    custom_filters: Optional[Dict[str, Any]] = None
    delivery_email: Optional[str] = None
    delivery_format: Optional[str] = None
    include_attachments: Optional[bool] = None
    notify_on_generation: Optional[bool] = None
    notify_on_failure: Optional[bool] = None


class Subscription(SubscriptionBase):
    id: int
    next_generation_date: Optional[datetime] = None
    last_generated_date: Optional[datetime] = None
    last_generated_file_path: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Relationship Schemas
class AccountManagerPartnerBase(BaseModel):
    account_manager_id: int
    partner_id: int
    is_primary: Optional[bool] = False
    assignment_date: Optional[datetime] = None
    responsibilities: Optional[str] = None
    notes: Optional[str] = None


class AccountManagerPartnerCreate(AccountManagerPartnerBase):
    pass


class AccountManagerPartner(AccountManagerPartnerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


class AccountManagerCustomerBase(BaseModel):
    account_manager_id: int
    customer_id: int
    is_primary: Optional[bool] = False
    assignment_date: Optional[datetime] = None
    responsibilities: Optional[str] = None
    notes: Optional[str] = None


class AccountManagerCustomerCreate(AccountManagerCustomerBase):
    pass


class AccountManagerCustomer(AccountManagerCustomerBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True
