"""Add GenAI Scorecard table

Revision ID: add_genai_scorecard
Revises: 843165255135, add_users_auth_table
Create Date: 2025-10-01 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_genai_scorecard'
down_revision = ('843165255135', 'add_users_auth_table')
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create enum types for GenAI Scorecard
    genai_use_case_type = postgresql.ENUM(
        'Common Use Case', 'Differentiated Use Case', 'Needle Moving Use Case(s)',
        name='genaiusecasetype'
    )
    genai_use_case_type.create(op.get_bind(), checkfirst=True)
    
    genai_journey_readiness = postgresql.ENUM(
        'LLM / ChatBot', 'Reasoning / 1 Agent', 'Team of Agents',
        name='genaijourneyreadiness'
    )
    genai_journey_readiness.create(op.get_bind(), checkfirst=True)
    
    data_scientist_count = postgresql.ENUM(
        '1-10', '10-100', '100+',
        name='datascientistcount'
    )
    data_scientist_count.create(op.get_bind(), checkfirst=True)
    
    nvidia_certification_level = postgresql.ENUM(
        'No certifications / programs', '1 certification / program', '2+ certifications / programs',
        name='nvidiacertificationlevel'
    )
    nvidia_certification_level.create(op.get_bind(), checkfirst=True)
    
    nvaie_adoption_readiness = postgresql.ENUM(
        'Aware but just Testing', '1-10 NVAIE Licenses / 1 CUDA + SDK', '10+ NVAIE Licenses / Multiple CUDA + SDK',
        name='nvaieadoptionreadiness'
    )
    nvaie_adoption_readiness.create(op.get_bind(), checkfirst=True)
    
    cuda_sdk_impact = postgresql.ENUM(
        'None / Minimal Impact', 'Good to Have / Moderate Impact', 'Must Have / Strong Impact',
        name='cudasdkimpact'
    )
    cuda_sdk_impact.create(op.get_bind(), checkfirst=True)
    
    gpu_demand = postgresql.ENUM(
        'Unknown', 'Moderate', 'Intensive',
        name='gpudemand'
    )
    gpu_demand.create(op.get_bind(), checkfirst=True)
    
    gpu_type = postgresql.ENUM(
        'None / Gaming GPUs', 'Hopper GPUs or Older', 'Blackwell GPUs',
        name='gputype'
    )
    gpu_type.create(op.get_bind(), checkfirst=True)
    
    deployment_scale = postgresql.ENUM(
        'Beta or POC', 'Small Deployment', 'Large Deployed Base',
        name='deploymentscale'
    )
    deployment_scale.create(op.get_bind(), checkfirst=True)
    
    govt_program_count = postgresql.ENUM(
        'None', 'No prime / 1+ Sub', '1+ Prime / 2+ Sub',
        name='govtprogramcount'
    )
    govt_program_count.create(op.get_bind(), checkfirst=True)
    
    fedramp_certification = postgresql.ENUM(
        'Not yet', 'FEDRAMP Only', 'FEDRAMP + IL 5, 6, or 7',
        name='fedrampcertification'
    )
    fedramp_certification.create(op.get_bind(), checkfirst=True)
    
    willingness_to_share = postgresql.ENUM(
        'Not willing', 'Minimal willingness / trust', 'Complete willingness / trust',
        name='willingnesstoshare'
    )
    willingness_to_share.create(op.get_bind(), checkfirst=True)
    
    contract_value = postgresql.ENUM(
        '$0 - $10M', '$10M - $100M', '$100M+',
        name='contractvalue'
    )
    contract_value.create(op.get_bind(), checkfirst=True)
    
    startup_funding_level = postgresql.ENUM(
        '$0 - $50M', '$50 - $100M', '$100M+',
        name='startupfundinglevel'
    )
    startup_funding_level.create(op.get_bind(), checkfirst=True)
    
    annual_revenue_level = postgresql.ENUM(
        '$0 - $1M', '$1 - $5M', '$5M+',
        name='annualrevenuelevel'
    )
    annual_revenue_level.create(op.get_bind(), checkfirst=True)
    
    # Create genai_scorecards table
    op.create_table(
        'genai_scorecards',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('partner_id', sa.Integer(), nullable=False),
        
        # Assessment metadata
        sa.Column('assessment_date', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('assessed_by', sa.String(length=255), nullable=True),
        sa.Column('assessment_notes', sa.Text(), nullable=True),
        
        # Category 1: Use Case
        sa.Column('use_case_type', genai_use_case_type, nullable=True),
        sa.Column('use_case_score', sa.Integer(), nullable=True),
        sa.Column('use_case_notes', sa.Text(), nullable=True),
        
        # Category 2: Journey Readiness
        sa.Column('journey_readiness', genai_journey_readiness, nullable=True),
        sa.Column('journey_readiness_score', sa.Integer(), nullable=True),
        sa.Column('journey_readiness_notes', sa.Text(), nullable=True),
        
        # Category 3: Data Scientists
        sa.Column('data_scientist_count', data_scientist_count, nullable=True),
        sa.Column('data_scientist_score', sa.Integer(), nullable=True),
        sa.Column('data_scientist_notes', sa.Text(), nullable=True),
        
        # Category 4: NVIDIA Certifications
        sa.Column('nvidia_certifications', nvidia_certification_level, nullable=True),
        sa.Column('nvidia_certifications_score', sa.Integer(), nullable=True),
        sa.Column('nvidia_certifications_notes', sa.Text(), nullable=True),
        
        # Category 5: NVAIE Adoption
        sa.Column('nvaie_adoption', nvaie_adoption_readiness, nullable=True),
        sa.Column('nvaie_adoption_score', sa.Integer(), nullable=True),
        sa.Column('nvaie_adoption_notes', sa.Text(), nullable=True),
        
        # Category 6: CUDA/SDK Impact
        sa.Column('cuda_sdk_impact', cuda_sdk_impact, nullable=True),
        sa.Column('cuda_sdk_impact_score', sa.Integer(), nullable=True),
        sa.Column('cuda_sdk_impact_notes', sa.Text(), nullable=True),
        
        # Category 7: GPU Demand
        sa.Column('gpu_demand', gpu_demand, nullable=True),
        sa.Column('gpu_demand_score', sa.Integer(), nullable=True),
        sa.Column('gpu_demand_notes', sa.Text(), nullable=True),
        
        # Category 8: GPU Type
        sa.Column('gpu_type', gpu_type, nullable=True),
        sa.Column('gpu_type_score', sa.Integer(), nullable=True),
        sa.Column('gpu_type_notes', sa.Text(), nullable=True),
        
        # Category 9: Deployment Scale
        sa.Column('deployment_scale', deployment_scale, nullable=True),
        sa.Column('deployment_scale_score', sa.Integer(), nullable=True),
        sa.Column('deployment_scale_notes', sa.Text(), nullable=True),
        
        # Category 10: Government Programs
        sa.Column('govt_programs', govt_program_count, nullable=True),
        sa.Column('govt_programs_score', sa.Integer(), nullable=True),
        sa.Column('govt_programs_notes', sa.Text(), nullable=True),
        
        # Category 11: FEDRAMP Certification
        sa.Column('fedramp_certification', fedramp_certification, nullable=True),
        sa.Column('fedramp_certification_score', sa.Integer(), nullable=True),
        sa.Column('fedramp_certification_notes', sa.Text(), nullable=True),
        
        # Category 12: Willingness to Share
        sa.Column('willingness_to_share', willingness_to_share, nullable=True),
        sa.Column('willingness_to_share_score', sa.Integer(), nullable=True),
        sa.Column('willingness_to_share_notes', sa.Text(), nullable=True),
        
        # Category 13: Contract Value
        sa.Column('contract_value', contract_value, nullable=True),
        sa.Column('contract_value_score', sa.Integer(), nullable=True),
        sa.Column('contract_value_notes', sa.Text(), nullable=True),
        
        # Category 14: Startup Funding
        sa.Column('startup_funding', startup_funding_level, nullable=True),
        sa.Column('startup_funding_score', sa.Integer(), nullable=True),
        sa.Column('startup_funding_notes', sa.Text(), nullable=True),
        
        # Category 15: Annual Revenue
        sa.Column('annual_revenue_level', annual_revenue_level, nullable=True),
        sa.Column('annual_revenue_score', sa.Integer(), nullable=True),
        sa.Column('annual_revenue_notes', sa.Text(), nullable=True),
        
        # Calculated total score
        sa.Column('total_score', sa.Integer(), nullable=True),
        
        # Standard metadata
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('NOW()')),
        sa.Column('updated_at', sa.DateTime(), nullable=True, onupdate=sa.text('NOW()')),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        
        # Constraints
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['partner_id'], ['partners.id'], ondelete='CASCADE')
    )
    
    # Create indexes
    op.create_index(op.f('ix_genai_scorecards_partner_id'), 'genai_scorecards', ['partner_id'], unique=False)
    op.create_index(op.f('ix_genai_scorecards_assessment_date'), 'genai_scorecards', ['assessment_date'], unique=False)
    op.create_index(op.f('ix_genai_scorecards_total_score'), 'genai_scorecards', ['total_score'], unique=False)


def downgrade() -> None:
    # Drop table and indexes
    op.drop_index(op.f('ix_genai_scorecards_total_score'), table_name='genai_scorecards')
    op.drop_index(op.f('ix_genai_scorecards_assessment_date'), table_name='genai_scorecards')
    op.drop_index(op.f('ix_genai_scorecards_partner_id'), table_name='genai_scorecards')
    op.drop_table('genai_scorecards')
    
    # Drop enum types
    postgresql.ENUM(name='annualrevenuelevel').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='startupfundinglevel').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='contractvalue').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='willingnesstoshare').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='fedrampcertification').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='govtprogramcount').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='deploymentscale').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='gputype').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='gpudemand').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='cudasdkimpact').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='nvaieadoptionreadiness').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='nvidiacertificationlevel').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='datascientistcount').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='genaijourneyreadiness').drop(op.get_bind(), checkfirst=True)
    postgresql.ENUM(name='genaiusecasetype').drop(op.get_bind(), checkfirst=True)

