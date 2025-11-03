# Models module

from .partner import Partner
from .customer import Customer
from .competency import Competency
from .software_stack import SoftwareStack
from .partner_competency import PartnerCompetency
from .partner_software import PartnerSoftware
from .customer_software import CustomerSoftware
from .industry_hierarchy import IndustryHierarchy
from .genai_scorecard import GenAIScorecard
from .event import Event
from .event_attendance import EventAttendance
from .enums import (
    PartnerType, PartnerTier, CustomerType, CompanySize, CompetencyLevel,
    Industry, IndustryHierarchyLevel, PublicSectorSubIndustry, SoftwareUsageLevel,
    AccountManagerRole, ReportType, SubscriptionFrequency, SubscriptionStatus,
    GenAIScoreLevel, GenAIUseCaseType, GenAIJourneyReadiness, DataScientistCount,
    NVIDIACertificationLevel, NVAIEAdoptionReadiness, CUDASDKImpact, GPUDemand,
    GPUType, DeploymentScale, GovtProgramCount, FEDRAMPCertification,
    WillingnessToShare, ContractValue, StartupFundingLevel, AnnualRevenueLevel,
    EventType, ParticipationType, RegistrationStatus, SponsorshipLevel, BoothSize,
    TeamRole
)
from .account_manager import AccountManager
from .report import Report
from .subscription import Subscription
from .account_manager_partner import AccountManagerPartner
from .account_manager_customer import AccountManagerCustomer
from .customer_alias import CustomerAlias
from .nvidia_employee import NvidiaEmployee
from .nvidia_employee_assignment import NvidiaEmployeeAssignment

__all__ = [
    "Partner",
    "Customer", 
    "Competency",
    "SoftwareStack",
    "PartnerCompetency",
    "PartnerSoftware",
    "CustomerSoftware",
    "IndustryHierarchy",
    "GenAIScorecard",
    "Event",
    "EventAttendance",
    "AccountManager",
    "Report",
    "Subscription",
    "AccountManagerPartner",
    "AccountManagerCustomer",
    "CustomerAlias",
    "NvidiaEmployee",
    "NvidiaEmployeeAssignment",
    "PartnerType",
    "PartnerTier",
    "CustomerType",
    "CompanySize",
    "CompetencyLevel",
    "Industry",
    "IndustryHierarchyLevel",
    "PublicSectorSubIndustry",
    "SoftwareUsageLevel",
    "AccountManagerRole",
    "ReportType",
    "SubscriptionFrequency",
    "SubscriptionStatus",
    "EventType",
    "ParticipationType",
    "RegistrationStatus",
    "SponsorshipLevel",
    "BoothSize",
    "GenAIScoreLevel",
    "GenAIUseCaseType",
    "GenAIJourneyReadiness",
    "DataScientistCount",
    "NVIDIACertificationLevel",
    "NVAIEAdoptionReadiness",
    "CUDASDKImpact",
    "GPUDemand",
    "GPUType",
    "DeploymentScale",
    "GovtProgramCount",
    "FEDRAMPCertification",
    "WillingnessToShare",
    "ContractValue",
    "StartupFundingLevel",
    "AnnualRevenueLevel",
    "TeamRole"
]
