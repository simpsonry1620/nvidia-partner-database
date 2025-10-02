from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Float, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
from app.models.enums import (
    GenAIScoreLevel,
    GenAIUseCaseType,
    GenAIJourneyReadiness,
    DataScientistCount,
    NVIDIACertificationLevel,
    NVAIEAdoptionReadiness,
    CUDASDKImpact,
    GPUDemand,
    GPUType,
    DeploymentScale,
    GovtProgramCount,
    FEDRAMPCertification,
    WillingnessToShare,
    ContractValue,
    StartupFundingLevel,
    AnnualRevenueLevel
)


class GenAIScorecard(Base):
    """
    GenAI Scorecard Model
    
    Stores GenAI/Agentic AI scorecard evaluations for partners.
    Adapted from HCLS team methodology to assess companies for engagement.
    
    The scorecard evaluates partners across 15 categories with scores of 1, 5, or 10:
    - Needle-Moving Potential / Use Case
    - GenAI Journey Readiness
    - # of Data Scientists / AI Developers
    - NVIDIA Certifications
    - NVAIE / CUDA / SDK Adoption Readiness
    - Impact of CUDA/SDK
    - GPU Demand
    - GPUs in Enterprise / Cloud
    - Deployment @ Scale
    - Number of Govt Programs (Prime / Sub)
    - Certified for FEDRAMP or IL 5/6/7
    - Willingness to Share Learnings with NVIDIA
    - Public Sector Contracts (Total Award Ceiling)
    - Start-up Funding
    - Annual Revenue
    
    Relationships:
    - Many-to-one with partners (one partner can have multiple scorecard assessments over time)
    
    Business Rules:
    - Each scorecard is linked to a specific partner
    - Scores range from 1 (low) to 10 (high) with 5 being medium
    - Total score is calculated from all category scores
    - Multiple scorecards can be created for a partner to track progress over time
    """
    __tablename__ = "genai_scorecards"
    
    id = Column(Integer, primary_key=True, index=True)
    partner_id = Column(Integer, ForeignKey("partners.id"), nullable=False, index=True)
    
    # Assessment metadata
    assessment_date = Column(DateTime, nullable=False, default=func.now())
    assessed_by = Column(String(255))  # Who performed the assessment
    assessment_notes = Column(Text)     # Overall notes about the assessment
    
    # Category 1: Needle-Moving Potential / Use Case
    use_case_type = Column(Enum(GenAIUseCaseType))
    use_case_score = Column(Integer)  # 1, 5, or 10
    use_case_notes = Column(Text)
    
    # Category 2: GenAI Journey Readiness
    journey_readiness = Column(Enum(GenAIJourneyReadiness))
    journey_readiness_score = Column(Integer)  # 1, 5, or 10
    journey_readiness_notes = Column(Text)
    
    # Category 3: # of Data Scientists / AI Developers
    data_scientist_count = Column(Enum(DataScientistCount))
    data_scientist_score = Column(Integer)  # 1, 5, or 10
    data_scientist_notes = Column(Text)
    
    # Category 4: NVIDIA Certifications
    nvidia_certifications = Column(Enum(NVIDIACertificationLevel))
    nvidia_certifications_score = Column(Integer)  # 1, 5, or 10
    nvidia_certifications_notes = Column(Text)
    
    # Category 5: NVAIE / CUDA / SDK Adoption Readiness
    nvaie_adoption = Column(Enum(NVAIEAdoptionReadiness))
    nvaie_adoption_score = Column(Integer)  # 1, 5, or 10
    nvaie_adoption_notes = Column(Text)
    
    # Category 6: Impact of CUDA/SDK
    cuda_sdk_impact = Column(Enum(CUDASDKImpact))
    cuda_sdk_impact_score = Column(Integer)  # 1, 5, or 10
    cuda_sdk_impact_notes = Column(Text)
    
    # Category 7: GPU Demand
    gpu_demand = Column(Enum(GPUDemand))
    gpu_demand_score = Column(Integer)  # 1, 5, or 10
    gpu_demand_notes = Column(Text)
    
    # Category 8: GPUs in Enterprise / Cloud
    gpu_type = Column(Enum(GPUType))
    gpu_type_score = Column(Integer)  # 1, 5, or 10
    gpu_type_notes = Column(Text)
    
    # Category 9: Deployment @ Scale
    deployment_scale = Column(Enum(DeploymentScale))
    deployment_scale_score = Column(Integer)  # 1, 5, or 10
    deployment_scale_notes = Column(Text)
    
    # Category 10: Number of Govt Programs (Prime / Sub)
    govt_programs = Column(Enum(GovtProgramCount))
    govt_programs_score = Column(Integer)  # 1, 5, or 10
    govt_programs_notes = Column(Text)
    
    # Category 11: Certified for FEDRAMP or IL 5/6/7
    fedramp_certification = Column(Enum(FEDRAMPCertification))
    fedramp_certification_score = Column(Integer)  # 1, 5, or 10
    fedramp_certification_notes = Column(Text)
    
    # Category 12: Willingness to Share Learnings with NVIDIA
    willingness_to_share = Column(Enum(WillingnessToShare))
    willingness_to_share_score = Column(Integer)  # 1, 5, or 10
    willingness_to_share_notes = Column(Text)
    
    # Category 13: Public Sector Contracts (Total Award Ceiling)
    contract_value = Column(Enum(ContractValue))
    contract_value_score = Column(Integer)  # 1, 5, or 10
    contract_value_notes = Column(Text)
    
    # Category 14: Start-up Funding
    startup_funding = Column(Enum(StartupFundingLevel))
    startup_funding_score = Column(Integer)  # 1, 5, or 10
    startup_funding_notes = Column(Text)
    
    # Category 15: Annual Revenue
    annual_revenue_level = Column(Enum(AnnualRevenueLevel))
    annual_revenue_score = Column(Integer)  # 1, 5, or 10
    annual_revenue_notes = Column(Text)
    
    # Calculated total score
    total_score = Column(Integer)  # Sum of all category scores (max 150)
    
    # Standard metadata fields
    created_at = Column(DateTime, nullable=False, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    partner = relationship("Partner", backref="genai_scorecards")
    
    def calculate_total_score(self):
        """Calculate total score from all category scores"""
        scores = [
            self.use_case_score or 0,
            self.journey_readiness_score or 0,
            self.data_scientist_score or 0,
            self.nvidia_certifications_score or 0,
            self.nvaie_adoption_score or 0,
            self.cuda_sdk_impact_score or 0,
            self.gpu_demand_score or 0,
            self.gpu_type_score or 0,
            self.deployment_scale_score or 0,
            self.govt_programs_score or 0,
            self.fedramp_certification_score or 0,
            self.willingness_to_share_score or 0,
            self.contract_value_score or 0,
            self.startup_funding_score or 0,
            self.annual_revenue_score or 0,
        ]
        self.total_score = sum(scores)
        return self.total_score

