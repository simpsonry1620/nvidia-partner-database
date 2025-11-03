from enum import Enum


class TeamRole(str, Enum):
    """Team-of-Four roles for NVIDIA ownership assignments"""
    ACCOUNT_PIC = "ACCOUNT_PIC"
    SALES_OWNER = "SALES_OWNER"
    DEVREL_OWNER = "DEVREL_OWNER"
    INCEPTION_OWNER = "INCEPTION_OWNER"
    SA_DEVTECH_OWNER = "SA_DEVTECH_OWNER"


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


# GenAI Scorecard Enums
class GenAIScoreLevel(int, Enum):
    """GenAI Scorecard Score Levels"""
    LOW = 1           # 1 point - Low potential/readiness
    MEDIUM = 5        # 5 points - Medium potential/readiness
    HIGH = 10         # 10 points - High potential/readiness


class GenAIUseCaseType(str, Enum):
    """GenAI Use Case Types"""
    COMMON = "Common Use Case"
    DIFFERENTIATED = "Differentiated Use Case"
    NEEDLE_MOVING = "Needle Moving Use Case(s)"


class GenAIJourneyReadiness(str, Enum):
    """GenAI Journey Readiness Levels"""
    LLM_CHATBOT = "LLM / ChatBot"
    REASONING = "Reasoning / 1 Agent"
    TEAM_OF_AGENTS = "Team of Agents"


class DataScientistCount(str, Enum):
    """Data Scientists / AI Developers Count"""
    SMALL = "1-10"
    MEDIUM = "10-100"
    LARGE = "100+"


class NVIDIACertificationLevel(str, Enum):
    """NVIDIA Certification Level"""
    NONE = "No certifications / programs"
    SINGLE = "1 certification / program"
    MULTIPLE = "2+ certifications / programs"


class NVAIEAdoptionReadiness(str, Enum):
    """NVAIE / CUDA / SDK Adoption Readiness"""
    AWARE = "Aware but just Testing"
    LIMITED = "1-10 NVAIE Licenses / 1 CUDA + SDK"
    EXTENSIVE = "10+ NVAIE Licenses / Multiple CUDA + SDK"


class CUDASDKImpact(str, Enum):
    """Impact of CUDA/SDK"""
    MINIMAL = "None / Minimal Impact"
    MODERATE = "Good to Have / Moderate Impact"
    CRITICAL = "Must Have / Strong Impact"


class GPUDemand(str, Enum):
    """GPU Demand Level"""
    UNKNOWN = "Unknown"
    MODERATE = "Moderate"
    INTENSIVE = "Intensive"


class GPUType(str, Enum):
    """GPU Type in Enterprise / Cloud"""
    NONE_GAMING = "None / Gaming GPUs"
    HOPPER_OLDER = "Hopper GPUs or Older"
    BLACKWELL = "Blackwell GPUs"


class DeploymentScale(str, Enum):
    """Deployment @ Scale Level"""
    BETA_POC = "Beta or POC"
    SMALL = "Small Deployment"
    LARGE = "Large Deployed Base"


class GovtProgramCount(str, Enum):
    """Number of Government Programs"""
    NONE = "None"
    SUBCONTRACTOR = "No prime / 1+ Sub"
    PRIME = "1+ Prime / 2+ Sub"


class FEDRAMPCertification(str, Enum):
    """FEDRAMP / IL Certification Level"""
    NOT_CERTIFIED = "Not yet"
    FEDRAMP_ONLY = "FEDRAMP Only"
    FEDRAMP_IL = "FEDRAMP + IL 5, 6, or 7"


class WillingnessToShare(str, Enum):
    """Willingness to Share Learnings with NVIDIA"""
    NOT_WILLING = "Not willing"
    MINIMAL = "Minimal willingness / trust"
    COMPLETE = "Complete willingness / trust"


class ContractValue(str, Enum):
    """Public Sector Contract Value"""
    SMALL = "$0 - $10M"
    MEDIUM = "$10M - $100M"
    LARGE = "$100M+"


class StartupFundingLevel(str, Enum):
    """Start-up Funding Level"""
    SMALL = "$0 - $50M"
    MEDIUM = "$50 - $100M"
    LARGE = "$100M+"


class AnnualRevenueLevel(str, Enum):
    """Annual Revenue Level"""
    SMALL = "$0 - $1M"
    MEDIUM = "$1 - $5M"
    LARGE = "$5M+"


# Event Tracking Enums
class EventType(str, Enum):
    """Event Types"""
    CONFERENCE = "Conference"
    WORKSHOP = "Workshop"
    WEBINAR = "Webinar"
    TRADE_SHOW = "Trade Show"
    TRAINING = "Training"
    MEETUP = "Meetup"
    SUMMIT = "Summit"
    EXPO = "Expo"


class ParticipationType(str, Enum):
    """Event Participation Types"""
    ATTENDEE = "Attendee"
    SPONSOR = "Sponsor"
    EXHIBITOR = "Exhibitor"
    SPEAKER = "Speaker"


class RegistrationStatus(str, Enum):
    """Event Registration Status"""
    REGISTERED = "Registered"
    CONFIRMED = "Confirmed"
    ATTENDED = "Attended"
    NO_SHOW = "No-Show"
    CANCELLED = "Cancelled"


class SponsorshipLevel(str, Enum):
    """Event Sponsorship Levels"""
    PLATINUM = "Platinum"
    GOLD = "Gold"
    SILVER = "Silver"
    BRONZE = "Bronze"
    DIAMOND = "Diamond"
    PRESENTING = "Presenting"


class BoothSize(str, Enum):
    """Exhibitor Booth Sizes"""
    SIZE_10X10 = "10x10"
    SIZE_10X20 = "10x20"
    SIZE_20X20 = "20x20"
    SIZE_20X30 = "20x30"
    SIZE_30X30 = "30x30"
    SIZE_40X40 = "40x40"
