from enum import Enum


class PartnerType(str, Enum):
    """NVIDIA Partner Types"""
    SOLUTION_PROVIDER = "SP"
    OEM = "OEM"
    SPECIALTY_OEM = "Specialty OEM"
    STORAGE = "Storage"
    ISV = "ISV"
    INCEPTION = "Inception"
    FEDERAL_SYSTEM_INTEGRATOR = "FSI"
    CLOUD = "CSP"
    DEFENSE_DISRUPTOR = "Defense Disruptors"
    GLOBAL_SYSTEM_INTEGRATOR = "GSI"
    SERVICE_DELIVERY_PARTNER = "SDP"
    DISTRIBUTION = "Distribution"


class PartnerTier(str, Enum):
    """NVIDIA Partner Tiers"""
    ELITE = "Elite"
    PREFERRED = "Preferred"
    PARTNER = "Partner"


class CustomerType(str, Enum):
    """Customer Types"""
    ENTERPRISE = "Enterprise"
    SMB = "SMB"
    STARTUP = "Startup"
    GOVERNMENT = "Government"
    EDUCATION = "Education"
    HEALTHCARE = "Healthcare"


class CompanySize(str, Enum):
    """Company Size Categories"""
    SMALL = "1-10"
    MEDIUM = "11-50"
    LARGE = "51-200"
    ENTERPRISE = "200+"


class CompetencyLevel(str, Enum):
    """Competency Levels"""
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"
    EXPERT = "Expert"


class Industry(str, Enum):
    """Primary Industries - Level 0 Categories"""
    ARCHITECTURE_ENGINEERING_CONSTRUCTION = "Architecture, Engineering, Construction, and Operations"
    AUTOMOTIVE = "Automotive"
    CONSUMER_INTERNET = "Consumer Internet"
    DISTRIBUTION = "Distribution"
    ENERGY = "Energy"
    FINANCIAL_SERVICES = "Financial Services"
    GAMING = "Gaming"
    GENERAL_INDEPENDENT_SOFTWARE_VENDOR = "General Independent Software Vendor"
    GLOBAL_PUBLIC_SECTOR = "Global Public Sector"
    HEALTHCARE_LIFE_SCIENCES = "Healthcare and Life Sciences"
    INDUSTRIAL_MANUFACTURING = "Industrial and Manufacturing"
    MEDIA_ENTERTAINMENT = "Media and Entertainment"
    OEM = "OEM"
    US_PUBLIC_SECTOR = "US Public Sector"
    RESTAURANTS_QUICK_SERVICE = "Restaurants and Quick Service"
    RETAIL_CONSUMER_PACKAGED_GOODS = "Retail and Consumer Packaged Goods"
    ROBOTICS = "Robotics"
    SMART_CITIES_SPACES = "Smart Cities and Spaces"
    SUPERCOMPUTING = "Supercomputing"
    TELECOMMUNICATIONS = "Telecommunications"


class IndustryHierarchyLevel(str, Enum):
    """Industry Hierarchy Levels"""
    LEVEL_0 = "Level 0"  # Top-level industries
    LEVEL_1 = "Level 1"  # First sub-division
    LEVEL_2 = "Level 2"  # Second sub-division
    LEVEL_3 = "Level 3"  # Third sub-division
    LEVEL_4 = "Level 4"  # Fourth sub-division
    LEVEL_5 = "Level 5"  # Fifth sub-division (for future expansion)


class PublicSectorSubIndustry(str, Enum):
    """Public Sector Sub-Industries - Legacy, will be replaced by industry_hierarchies"""
    SLED = "SLED"  # State, Local, Education
    DOD = "DoD"    # Department of Defense
    CIVILIAN = "Civilian"
    # Add more as needed


class SoftwareUsageLevel(str, Enum):
    """Software Usage Levels"""
    PRIMARY = "Primary"
    SECONDARY = "Secondary"
    EVALUATING = "Evaluating"
    PLANNING = "Planning"


class AccountManagerRole(str, Enum):
    """Account Manager Roles"""
    SENIOR_ACCOUNT_MANAGER = "Senior Account Manager"
    ACCOUNT_MANAGER = "Account Manager"
    ASSOCIATE_ACCOUNT_MANAGER = "Associate Account Manager"
    PARTNER_ACCOUNT_MANAGER = "Partner Account Manager"
    CUSTOMER_SUCCESS_MANAGER = "Customer Success Manager"


class ReportType(str, Enum):
    """Report Types"""
    PARTNER_PERFORMANCE = "Partner Performance"
    CUSTOMER_ANALYTICS = "Customer Analytics"
    COMPETENCY_ANALYSIS = "Competency Analysis"
    SOFTWARE_ADOPTION = "Software Adoption"
    REVENUE_ANALYSIS = "Revenue Analysis"
    INDUSTRY_FOCUS = "Industry Focus"
    GROWTH_METRICS = "Growth Metrics"
    MARKET_PENETRATION = "Market Penetration"
    TECHNOLOGY_ADOPTION = "Technology Adoption"
    CUSTOMER_HIERARCHY = "Customer Hierarchy"


class SubscriptionFrequency(str, Enum):
    """Subscription Frequencies"""
    DAILY = "Daily"
    WEEKLY = "Weekly"
    MONTHLY = "Monthly"
    QUARTERLY = "Quarterly"
    YEARLY = "Yearly"
    ON_DEMAND = "On Demand"


class SubscriptionStatus(str, Enum):
    """Subscription Status"""
    ACTIVE = "Active"
    PAUSED = "Paused"
    CANCELLED = "Cancelled"
    EXPIRED = "Expired"


class UserRole(str, Enum):
    """Web Portal User Roles"""
    SYSTEM_ADMIN = "SYSTEM_ADMIN"  # Can create users + full access
    EDITOR = "EDITOR"              # Can create/modify partners and customers
    VIEWER = "VIEWER"              # Read-only + POS report processing
