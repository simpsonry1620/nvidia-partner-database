from typing import List, Optional, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, validator, model_validator
from app.models.enums import (
    AccountManagerRole, ReportType, SubscriptionFrequency, SubscriptionStatus,
    CustomerType, CompanySize, Industry, IndustryHierarchyLevel, UserRole,
    GenAIScoreLevel, GenAIUseCaseType, GenAIJourneyReadiness, DataScientistCount,
    NVIDIACertificationLevel, NVAIEAdoptionReadiness, CUDASDKImpact, GPUDemand,
    GPUType, DeploymentScale, GovtProgramCount, FEDRAMPCertification,
    WillingnessToShare, ContractValue, StartupFundingLevel, AnnualRevenueLevel,
    EventType, ParticipationType, RegistrationStatus, SponsorshipLevel,
    TeamRole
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
    
    # External system URLs
    salesforce_url: Optional[str] = None
    govwin_url: Optional[str] = None
    usaspending_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    
    # Ownership information
    account_owner: Optional[str] = None
    sa_owner: Optional[str] = None
    
    # Employee counts by department
    sales_employee_count: Optional[int] = None
    developer_employee_count: Optional[int] = None
    business_development_employee_count: Optional[int] = None
    support_employee_count: Optional[int] = None
    other_employee_count: Optional[int] = None
    
    # Employee growth metrics (1 year, as percentage)
    sales_employee_1yr_growth: Optional[float] = None
    developer_employee_1yr_growth: Optional[float] = None
    business_development_employee_1yr_growth: Optional[float] = None
    support_employee_1yr_growth: Optional[float] = None
    other_employee_1yr_growth: Optional[float] = None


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
    
    # External system URLs
    salesforce_url: Optional[str] = None
    govwin_url: Optional[str] = None
    usaspending_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    
    # Ownership information
    account_owner: Optional[str] = None
    sa_owner: Optional[str] = None
    
    # Employee counts by department
    sales_employee_count: Optional[int] = None
    developer_employee_count: Optional[int] = None
    business_development_employee_count: Optional[int] = None
    support_employee_count: Optional[int] = None
    other_employee_count: Optional[int] = None
    
    # Employee growth metrics (1 year, as percentage)
    sales_employee_1yr_growth: Optional[float] = None
    developer_employee_1yr_growth: Optional[float] = None
    business_development_employee_1yr_growth: Optional[float] = None
    support_employee_1yr_growth: Optional[float] = None
    other_employee_1yr_growth: Optional[float] = None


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
    
    # Canonical name from authoritative source (all optional)
    canonical_name: Optional[str] = None
    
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
    
    # Canonical name from authoritative source (all optional)
    canonical_name: Optional[str] = None
    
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
    """Base schema for Account Manager - email removed (handled in users table)"""
    name: str
    # email removed - authentication handled in users table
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
    """Create schema - no email required"""
    pass


class AccountManagerUpdate(BaseModel):
    """Update schema - all fields optional, email removed"""
    name: Optional[str] = None
    # email removed - authentication handled in users table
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


# User Schemas (Web Portal Authentication)
class UserBase(BaseModel):
    """Base schema for User"""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.VIEWER
    account_manager_id: Optional[int] = None
    is_active: bool = True


class UserCreate(BaseModel):
    """Schema for creating a new user"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.VIEWER
    account_manager_id: Optional[int] = None
    
    @validator('password')
    def validate_password_strength(cls, v):
        """Validate password meets minimum security requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[UserRole] = None
    account_manager_id: Optional[int] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)
    
    @validator('password')
    def validate_password_strength(cls, v):
        """Validate password meets minimum security requirements"""
        if v is None:
            return v
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserResponse(UserBase):
    """Schema for user responses (no password)"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserLoginResponse(BaseModel):
    """Schema for login response"""
    user: UserResponse
    token: Optional[str] = None  # For future JWT implementation
    message: str = "Login successful"


# Report Schemas
class ReportBase(BaseModel):
    name: str
    report_type: ReportType
    description: Optional[str] = None
    parameters: Optional[Dict[str, Any]] = None
    default_frequency: Optional[str] = None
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


# GenAI Scorecard Schemas
class GenAIScorecardBase(BaseModel):
    partner_id: int
    assessment_date: Optional[datetime] = None
    assessed_by: Optional[str] = None
    assessment_notes: Optional[str] = None
    
    # Category 1: Needle-Moving Potential / Use Case
    use_case_type: Optional[GenAIUseCaseType] = None
    use_case_score: Optional[int] = Field(None, ge=1, le=10)
    use_case_notes: Optional[str] = None
    
    # Category 2: GenAI Journey Readiness
    journey_readiness: Optional[GenAIJourneyReadiness] = None
    journey_readiness_score: Optional[int] = Field(None, ge=1, le=10)
    journey_readiness_notes: Optional[str] = None
    
    # Category 3: # of Data Scientists / AI Developers
    data_scientist_count: Optional[DataScientistCount] = None
    data_scientist_score: Optional[int] = Field(None, ge=1, le=10)
    data_scientist_notes: Optional[str] = None
    
    # Category 4: NVIDIA Certifications
    nvidia_certifications: Optional[NVIDIACertificationLevel] = None
    nvidia_certifications_score: Optional[int] = Field(None, ge=1, le=10)
    nvidia_certifications_notes: Optional[str] = None
    
    # Category 5: NVAIE / CUDA / SDK Adoption Readiness
    nvaie_adoption: Optional[NVAIEAdoptionReadiness] = None
    nvaie_adoption_score: Optional[int] = Field(None, ge=1, le=10)
    nvaie_adoption_notes: Optional[str] = None
    
    # Category 6: Impact of CUDA/SDK
    cuda_sdk_impact: Optional[CUDASDKImpact] = None
    cuda_sdk_impact_score: Optional[int] = Field(None, ge=1, le=10)
    cuda_sdk_impact_notes: Optional[str] = None
    
    # Category 7: GPU Demand
    gpu_demand: Optional[GPUDemand] = None
    gpu_demand_score: Optional[int] = Field(None, ge=1, le=10)
    gpu_demand_notes: Optional[str] = None
    
    # Category 8: GPUs in Enterprise / Cloud
    gpu_type: Optional[GPUType] = None
    gpu_type_score: Optional[int] = Field(None, ge=1, le=10)
    gpu_type_notes: Optional[str] = None
    
    # Category 9: Deployment @ Scale
    deployment_scale: Optional[DeploymentScale] = None
    deployment_scale_score: Optional[int] = Field(None, ge=1, le=10)
    deployment_scale_notes: Optional[str] = None
    
    # Category 10: Number of Govt Programs (Prime / Sub)
    govt_programs: Optional[GovtProgramCount] = None
    govt_programs_score: Optional[int] = Field(None, ge=1, le=10)
    govt_programs_notes: Optional[str] = None
    
    # Category 11: Certified for FEDRAMP or IL 5/6/7
    fedramp_certification: Optional[FEDRAMPCertification] = None
    fedramp_certification_score: Optional[int] = Field(None, ge=1, le=10)
    fedramp_certification_notes: Optional[str] = None
    
    # Category 12: Willingness to Share Learnings with NVIDIA
    willingness_to_share: Optional[WillingnessToShare] = None
    willingness_to_share_score: Optional[int] = Field(None, ge=1, le=10)
    willingness_to_share_notes: Optional[str] = None
    
    # Category 13: Public Sector Contracts (Total Award Ceiling)
    contract_value: Optional[ContractValue] = None
    contract_value_score: Optional[int] = Field(None, ge=1, le=10)
    contract_value_notes: Optional[str] = None
    
    # Category 14: Start-up Funding
    startup_funding: Optional[StartupFundingLevel] = None
    startup_funding_score: Optional[int] = Field(None, ge=1, le=10)
    startup_funding_notes: Optional[str] = None
    
    # Category 15: Annual Revenue
    annual_revenue_level: Optional[AnnualRevenueLevel] = None
    annual_revenue_score: Optional[int] = Field(None, ge=1, le=10)
    annual_revenue_notes: Optional[str] = None


class GenAIScorecardCreate(GenAIScorecardBase):
    """Schema for creating a new GenAI Scorecard"""
    pass


class GenAIScorecardUpdate(BaseModel):
    """Schema for updating an existing GenAI Scorecard"""
    assessment_date: Optional[datetime] = None
    assessed_by: Optional[str] = None
    assessment_notes: Optional[str] = None
    
    # Category scores and notes (all optional for partial updates)
    use_case_type: Optional[GenAIUseCaseType] = None
    use_case_score: Optional[int] = Field(None, ge=1, le=10)
    use_case_notes: Optional[str] = None
    
    journey_readiness: Optional[GenAIJourneyReadiness] = None
    journey_readiness_score: Optional[int] = Field(None, ge=1, le=10)
    journey_readiness_notes: Optional[str] = None
    
    data_scientist_count: Optional[DataScientistCount] = None
    data_scientist_score: Optional[int] = Field(None, ge=1, le=10)
    data_scientist_notes: Optional[str] = None
    
    nvidia_certifications: Optional[NVIDIACertificationLevel] = None
    nvidia_certifications_score: Optional[int] = Field(None, ge=1, le=10)
    nvidia_certifications_notes: Optional[str] = None
    
    nvaie_adoption: Optional[NVAIEAdoptionReadiness] = None
    nvaie_adoption_score: Optional[int] = Field(None, ge=1, le=10)
    nvaie_adoption_notes: Optional[str] = None
    
    cuda_sdk_impact: Optional[CUDASDKImpact] = None
    cuda_sdk_impact_score: Optional[int] = Field(None, ge=1, le=10)
    cuda_sdk_impact_notes: Optional[str] = None
    
    gpu_demand: Optional[GPUDemand] = None
    gpu_demand_score: Optional[int] = Field(None, ge=1, le=10)
    gpu_demand_notes: Optional[str] = None
    
    gpu_type: Optional[GPUType] = None
    gpu_type_score: Optional[int] = Field(None, ge=1, le=10)
    gpu_type_notes: Optional[str] = None
    
    deployment_scale: Optional[DeploymentScale] = None
    deployment_scale_score: Optional[int] = Field(None, ge=1, le=10)
    deployment_scale_notes: Optional[str] = None
    
    govt_programs: Optional[GovtProgramCount] = None
    govt_programs_score: Optional[int] = Field(None, ge=1, le=10)
    govt_programs_notes: Optional[str] = None
    
    fedramp_certification: Optional[FEDRAMPCertification] = None
    fedramp_certification_score: Optional[int] = Field(None, ge=1, le=10)
    fedramp_certification_notes: Optional[str] = None
    
    willingness_to_share: Optional[WillingnessToShare] = None
    willingness_to_share_score: Optional[int] = Field(None, ge=1, le=10)
    willingness_to_share_notes: Optional[str] = None
    
    contract_value: Optional[ContractValue] = None
    contract_value_score: Optional[int] = Field(None, ge=1, le=10)
    contract_value_notes: Optional[str] = None
    
    startup_funding: Optional[StartupFundingLevel] = None
    startup_funding_score: Optional[int] = Field(None, ge=1, le=10)
    startup_funding_notes: Optional[str] = None
    
    annual_revenue_level: Optional[AnnualRevenueLevel] = None
    annual_revenue_score: Optional[int] = Field(None, ge=1, le=10)
    annual_revenue_notes: Optional[str] = None


class GenAIScorecard(GenAIScorecardBase):
    """Schema for returning a GenAI Scorecard with metadata"""
    id: int
    total_score: Optional[int] = None  # Calculated total score
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


class GenAIScorecardSummary(BaseModel):
    """Simplified scorecard summary for list views"""
    id: int
    partner_id: int
    assessment_date: datetime
    assessed_by: Optional[str] = None
    total_score: Optional[int] = None
    created_at: datetime
    is_active: bool
    
    class Config:
        from_attributes = True


# Event Schemas
class EventBase(BaseModel):
    name: str
    event_code: Optional[str] = None
    description: Optional[str] = None
    event_type: EventType
    start_date: datetime
    end_date: datetime
    location: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    is_virtual: bool = False
    expected_attendees: Optional[int] = None
    actual_attendees: Optional[int] = None
    website_url: Optional[str] = None
    registration_url: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "EventBase":
        if self.start_date >= self.end_date:
            raise ValueError("start_date must be before end_date")
        return self


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    name: Optional[str] = None
    event_code: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[EventType] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    location: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    is_virtual: Optional[bool] = None
    expected_attendees: Optional[int] = None
    actual_attendees: Optional[int] = None
    website_url: Optional[str] = None
    registration_url: Optional[str] = None

    @model_validator(mode="after")
    def validate_dates(self) -> "EventUpdate":
        if self.start_date is not None and self.end_date is not None:
            if self.start_date >= self.end_date:
                raise ValueError("start_date must be before end_date")
        return self


class Event(EventBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


class EventAttendanceBase(BaseModel):
    event_id: int
    customer_id: Optional[int] = None
    partner_id: Optional[int] = None
    company_name: str
    participation_type: ParticipationType
    registration_status: RegistrationStatus
    registered: Optional[int] = None
    attended: Optional[int] = None
    sponsorship_level: Optional[SponsorshipLevel] = None
    booth_number: Optional[str] = None
    booth_size: Optional[str] = None
    exhibit_category: Optional[str] = None
    sessions_attended: Optional[List[str]] = None
    meetings_scheduled: Optional[int] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_business_rules(self) -> "EventAttendanceBase":
        if self.attended is not None and self.registered is not None:
            if self.attended > self.registered:
                raise ValueError("attended cannot exceed registered")
        # Require at least one of (customer_id, partner_id) or company_name
        if (self.customer_id is None and self.partner_id is None) and (not self.company_name or not self.company_name.strip()):
            raise ValueError("company_name is required when not linked to customer or partner")
        return self


class EventAttendanceCreate(EventAttendanceBase):
    pass


class EventAttendanceUpdate(BaseModel):
    customer_id: Optional[int] = None
    partner_id: Optional[int] = None
    company_name: Optional[str] = None
    participation_type: Optional[ParticipationType] = None
    registration_status: Optional[RegistrationStatus] = None
    registered: Optional[int] = None
    attended: Optional[int] = None
    sponsorship_level: Optional[SponsorshipLevel] = None
    booth_number: Optional[str] = None
    booth_size: Optional[str] = None
    exhibit_category: Optional[str] = None
    sessions_attended: Optional[List[str]] = None
    meetings_scheduled: Optional[int] = None
    notes: Optional[str] = None

    @model_validator(mode="after")
    def validate_business_rules(self) -> "EventAttendanceUpdate":
        if self.attended is not None and self.registered is not None:
            if self.attended > self.registered:
                raise ValueError("attended cannot exceed registered")
        return self


class EventAttendance(EventAttendanceBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Customer Alias Schemas
class CustomerAliasBase(BaseModel):
    alias_name: str = Field(..., min_length=1, max_length=255, description="Alternative name or variation")
    alias_type: Optional[str] = Field(None, max_length=50, description="Type of alias (abbreviation, acronym, etc.)")
    is_primary: bool = Field(False, description="True if this is the most common alternative name")
    created_by: Optional[str] = Field(None, max_length=100, description="User who added the alias (email)")
    notes: Optional[str] = Field(None, description="Additional context or source information")


class CustomerAliasCreate(CustomerAliasBase):
    pass


class CustomerAliasUpdate(BaseModel):
    alias_name: Optional[str] = Field(None, min_length=1, max_length=255, description="Alternative name or variation")
    alias_type: Optional[str] = Field(None, max_length=50, description="Type of alias (abbreviation, acronym, etc.)")
    is_primary: Optional[bool] = Field(None, description="True if this is the most common alternative name")
    created_by: Optional[str] = Field(None, max_length=100, description="User who added the alias (email)")
    notes: Optional[str] = Field(None, description="Additional context or source information")


class CustomerAlias(CustomerAliasBase):
    id: int
    customer_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_active: bool

    class Config:
        from_attributes = True


# Nvidia Employee Schemas
class NvidiaEmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255, description="Employee full name")
    title: Optional[str] = Field(None, max_length=255, description="Job title")
    organization: Optional[str] = Field(None, max_length=255, description="Organization/department")


class NvidiaEmployeeCreate(NvidiaEmployeeBase):
    """Schema for creating a new NVIDIA employee"""
    pass


class NvidiaEmployeeUpdate(BaseModel):
    """Schema for updating an existing NVIDIA employee"""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    title: Optional[str] = Field(None, max_length=255)
    organization: Optional[str] = Field(None, max_length=255)
    is_active: Optional[bool] = Field(None, description="Set to False to deactivate employee")


class NvidiaEmployeeOut(NvidiaEmployeeBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TeamOfFourRolesOut(BaseModel):
    partner_id: int
    roles: Dict[TeamRole, Optional[NvidiaEmployeeOut]]


class TeamOfFourUpsert(BaseModel):
    roles: Dict[TeamRole, Optional[int]]
