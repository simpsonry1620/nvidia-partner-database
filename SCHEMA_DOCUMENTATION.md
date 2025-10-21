# NVIDIA Partner Database - Schema Documentation

## 📊 **Database Overview**

The NVIDIA Partner Database is designed to store and manage information about NVIDIA partners and end customers, with support for vector similarity search and comprehensive business analytics.

### **Key Features:**
- **Partner Management**: Complete partner profiles with competencies, software usage, and business metrics
- **Customer Management**: Customer profiles with industry focus and technology adoption
- **Competency Tracking**: Partner competency levels across NVIDIA technology areas
- **Software Stack Integration**: Tracking of NVIDIA software usage by partners and customers
- **Business Analytics**: Revenue tracking, growth metrics, and adoption analytics
- **Vector Search**: Similarity search capabilities for finding related partners/customers

---

## 🗂️ **Database Schema**

### **Core Tables**

#### 1. **partners** - NVIDIA Partner Information
**Purpose**: Store comprehensive information about NVIDIA partners including business metrics, competencies, and software usage.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Partner contact name |
| `company_name` | String(255) | ✅ | Company name |
| `email` | String(255) | ✅ | Unique email address |
| `phone` | String(50) | ❌ | Contact phone number |
| `website` | String(255) | ❌ | Company website |
| `address` | Text | ❌ | Full address |
| `city` | String(100) | ❌ | City |
| `state` | String(100) | ❌ | State/Province |
| `country` | String(100) | ❌ | Country |
| `postal_code` | String(20) | ❌ | Postal/ZIP code |
| `partner_type` | Enum(PartnerType) | ❌ | Partner type (SP, OEM, ISV, etc.) |
| `partner_tier` | Enum(PartnerTier) | ❌ | Partner tier (Elite, Preferred, Partner) |
| `partner_since` | DateTime | ❌ | Partnership start date |
| `specializations` | ARRAY(String) | ❌ | Technology specializations |
| `total_revenue` | Float | ❌ | Total company revenue |
| `nvidia_revenue` | Float | ❌ | Revenue from NVIDIA business |
| `employee_count` | Integer | ❌ | Total employees |
| `developer_count` | Integer | ❌ | Total developers |
| `nvidia_developers` | Integer | ❌ | Developers working on NVIDIA solutions |
| `cagr` | Float | ❌ | Company CAGR |
| `nvidia_cagr` | Float | ❌ | NVIDIA business CAGR |
| `top_government_customers` | ARRAY(String) | ❌ | Top 3 government customers |
| `primary_industries` | ARRAY(String) | ❌ | Primary industries served |
| **External System URLs** | | | |
| `salesforce_url` | String(500) | ❌ | Salesforce partner record URL |
| `govwin_url` | String(500) | ❌ | GovWin partner profile URL |
| `usaspending_url` | String(500) | ❌ | USASpending.gov partner URL |
| `linkedin_url` | String(500) | ❌ | LinkedIn company profile URL |
| **Ownership Information** | | | |
| `account_owner` | String(255) | ❌ | Account owner name |
| `sa_owner` | String(255) | ❌ | Solutions Architect owner name |
| **Employee Counts by Department** | | | |
| `sales_employee_count` | Integer | ❌ | Number of sales employees |
| `developer_employee_count` | Integer | ❌ | Number of developer employees |
| `business_development_employee_count` | Integer | ❌ | Number of business development employees |
| `support_employee_count` | Integer | ❌ | Number of support employees |
| `other_employee_count` | Integer | ❌ | Number of other employees |
| **Employee Growth Metrics (1 Year)** | | | |
| `sales_employee_1yr_growth` | Float | ❌ | Sales employee 1-year growth % |
| `developer_employee_1yr_growth` | Float | ❌ | Developer employee 1-year growth % |
| `business_development_employee_1yr_growth` | Float | ❌ | Business development employee 1-year growth % |
| `support_employee_1yr_growth` | Float | ❌ | Support employee 1-year growth % |
| `other_employee_1yr_growth` | Float | ❌ | Other employee 1-year growth % |
| **Metadata** | | | |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

**Business Rules:**
- Email addresses must be unique across all partners
- Partner type and tier are optional but recommended for categorization
- Revenue fields should be in USD (millions)
- CAGR values should be percentages (e.g., 15.5 for 15.5%)
- Growth metrics should be percentages (e.g., 10.5 for 10.5% growth)
- External URLs should be complete URLs including protocol (https://)

#### 2. **customers** - NVIDIA End Customer Information
#### 3. **events** - NVIDIA Events, Conferences, Webinars, Workshops
**Purpose**: Store information about NVIDIA events for participation tracking and analytics.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Event name |
| `event_code` | String(100) | ❌ | Unique event code |
| `description` | Text | ❌ | Event description |
| `event_type` | Enum(EventType) | ✅ | Event type (Conference, Workshop, etc.) |
| `start_date` | DateTime | ✅ | Event start date/time |
| `end_date` | DateTime | ✅ | Event end date/time |
| `location` | String(255) | ❌ | Location description |
| `venue` | String(255) | ❌ | Venue name |
| `city` | String(100) | ❌ | City |
| `state` | String(100) | ❌ | State/Province |
| `country` | String(100) | ❌ | Country |
| `is_virtual` | Boolean | ✅ | Virtual event flag |
| `expected_attendees` | Integer | ❌ | Expected headcount |
| `actual_attendees` | Integer | ❌ | Actual headcount |
| `website_url` | String(500) | ❌ | Event website |
| `registration_url` | String(500) | ❌ | Registration page |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

Constraints/Indexes:
- CHECK: `start_date < end_date`
- Indexes: `event_code` (unique), `event_type`, `start_date`, `name`

#### 4. **event_attendance** - Organizational Participation in Events
**Purpose**: Track customer/partner participation at the company level with optional linking.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `event_id` | Integer | ✅ | FK → `events.id` (ON DELETE CASCADE) |
| `customer_id` | Integer | ❌ | FK → `customers.id` (ON DELETE SET NULL) |
| `partner_id` | Integer | ❌ | FK → `partners.id` (ON DELETE SET NULL) |
| `company_name` | String(255) | ✅ | Company/agency name |
| `participation_type` | Enum(ParticipationType) | ✅ | Attendee/Sponsor/Exhibitor/Speaker |
| `registration_status` | Enum(RegistrationStatus) | ✅ | Registered/Confirmed/Attended/No-Show/Cancelled |
| `registered` | Integer | ❌ | People registered |
| `attended` | Integer | ❌ | People attended |
| `sponsorship_level` | Enum(SponsorshipLevel) | ❌ | Sponsorship level |
| `booth_number` | String(50) | ❌ | Booth number |
| `booth_size` | String(50) | ❌ | Booth size text |
| `exhibit_category` | String(100) | ❌ | Exhibit category |
| `sessions_attended` | ARRAY(String) | ❌ | Session names/IDs |
| `meetings_scheduled` | Integer | ❌ | Meetings scheduled |
| `notes` | Text | ❌ | Additional notes |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

Indexes:
- `event_id`, `customer_id`, `partner_id`, `company_name`, `participation_type`, `registration_status`
- Composite partial: `(event_id, customer_id) WHERE customer_id IS NOT NULL`
- Composite partial: `(event_id, partner_id) WHERE partner_id IS NOT NULL`
**Purpose**: Store information about NVIDIA end customers including industry focus and technology adoption.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Customer/Company name |
| `email` | String(255) | ❌ | Contact email address |
| `phone` | String(50) | ❌ | Contact phone number |
| `website` | String(255) | ❌ | Company website |
| `address` | Text | ❌ | Full address |
| `city` | String(100) | ❌ | City |
| `state` | String(100) | ❌ | State/Province |
| `country` | String(100) | ❌ | Country |
| `customer_type` | Enum(CustomerType) | ❌ | Customer type (Enterprise, SMB, etc.) |
| `industry` | Enum(Industry) | ❌ | Primary industry |
| `sub_industry` | String(255) | ❌ | Sub-industry (e.g., SLED, DoD, Civilian) |
| `use_cases` | ARRAY(String) | ❌ | Use cases and applications |
| `technologies` | ARRAY(String) | ❌ | Technologies they use |
| `revenue` | Float | ❌ | Annual revenue (USD millions) |
| `employees` | Integer | ❌ | Total employees |
| `company_size` | Enum(CompanySize) | ❌ | Company size category |
| `nvidia_products` | ARRAY(String) | ❌ | NVIDIA products they use |
| `salesforce_url` | String(500) | ❌ | Salesforce account URL |
| `govwin_url` | String(500) | ❌ | GovWin profile URL |
| `usaspending_url` | String(500) | ❌ | USASpending.gov URL |
| `partner_referral` | String(255) | ❌ | Partner who referred them |
| `customer_since` | DateTime | ❌ | Customer relationship start date |
| `parent_customer_id` | Integer | ❌ | Foreign key to parent customer (hierarchical structure) |
| `hierarchy_level` | Integer | ✅ | Depth in hierarchy: 0=root, 1=child, up to 3 |
| `root_customer_id` | Integer | ❌ | Top-level ancestor id (self for roots) |
| `level1_customer_id` | Integer | ❌ | Direct parent id (null for roots) |
| `level2_customer_id` | Integer | ❌ | Grandparent id (null if not applicable) |
| `level3_customer_id` | Integer | ❌ | Great-grandparent id (null if not applicable) |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag (defaults to True) |

**Business Rules:**
- Only customer name is required - all other fields are optional
- Email addresses are optional and do not need to be unique
- Industry classification is optional but recommended for analytics
- Sub-industry is optional but useful for Public Sector customers
- Revenue should be in USD (millions)
- Parent customers can have multiple sub-customers (e.g., US Navy → San Diego Naval Base)
- Sub-customers inherit industry classification from parent for analytics
- Hierarchical structure supports government and enterprise customer relationships

### **Reference Tables**

#### 3. **competencies** - NVIDIA Competency Areas
**Purpose**: Define NVIDIA competency areas that partners can specialize in.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Competency name |
| `description` | Text | ❌ | Competency description |
| `is_active` | Boolean | ✅ | Active status flag |

**Predefined Competencies:**
- Visualization
- Compute
- NVIDIA Technologies
- Embedded Compute
- Networking
- DGX AI Compute Systems
- NVIDIA AI
- DGX Cloud
- NVIDIA Omniverse
- NVIDIA Virtual Desktops

#### 4. **software_stack** - NVIDIA Software Components
**Purpose**: Define NVIDIA software stack components for tracking usage.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Software name |
| `category` | String(100) | ❌ | Software category |
| `description` | Text | ❌ | Software description |
| `is_active` | Boolean | ✅ | Active status flag |

### **Relationship Tables**

#### 5. **partner_competencies** - Partner Competency Levels
**Purpose**: Track which competencies each partner has and at what level.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `partner_id` | Integer | ✅ | Foreign key to partners.id |
| `competency_id` | Integer | ✅ | Foreign key to competencies.id |
| `level` | Enum(CompetencyLevel) | ✅ | Competency level (Beginner→Expert) |
| `is_active` | Boolean | ✅ | Active status flag |
| `created_at` | DateTime | ✅ | Record creation timestamp |

**Business Rules:**
- A partner can have multiple competencies
- Each competency has a specific level (Beginner, Intermediate, Advanced, Expert)
- Competency levels indicate expertise depth

#### 6. **partner_software** - Partner Software Usage
**Purpose**: Track which NVIDIA software components partners use.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `partner_id` | Integer | ✅ | Foreign key to partners.id |
| `software_id` | Integer | ✅ | Foreign key to software_stack.id |
| `usage_level` | Enum(SoftwareUsageLevel) | ✅ | Usage level (Primary, Secondary, etc.) |
| `notes` | Text | ❌ | Additional notes |
| `is_active` | Boolean | ✅ | Active status flag |
| `created_at` | DateTime | ✅ | Record creation timestamp |

#### 7. **customer_software** - Customer Software Usage
**Purpose**: Track which NVIDIA software components customers use.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `customer_id` | Integer | ✅ | Foreign key to customers.id |
| `software_id` | Integer | ✅ | Foreign key to software_stack.id |
| `usage_level` | Enum(SoftwareUsageLevel) | ✅ | Usage level (Primary, Secondary, etc.) |
| `notes` | Text | ❌ | Additional notes |
| `is_active` | Boolean | ✅ | Active status flag |
| `created_at` | DateTime | ✅ | Record creation timestamp |

#### 8. **genai_scorecards** - GenAI/Agentic AI Partner Scorecards
**Purpose**: Track GenAI/Agentic AI assessment scorecards for partners to evaluate momentum and engagement potential.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `partner_id` | Integer | ✅ | Foreign key to partners.id |
| **Assessment Metadata** | | | |
| `assessment_date` | DateTime | ✅ | Date of assessment |
| `assessed_by` | String(255) | ❌ | Name of person who performed assessment |
| `assessment_notes` | Text | ❌ | Overall notes about the assessment |
| **Category 1: Needle-Moving Potential** | | | |
| `use_case_type` | Enum(GenAIUseCaseType) | ❌ | Use case classification |
| `use_case_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `use_case_notes` | Text | ❌ | Category notes |
| **Category 2: GenAI Journey Readiness** | | | |
| `journey_readiness` | Enum(GenAIJourneyReadiness) | ❌ | Readiness level |
| `journey_readiness_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `journey_readiness_notes` | Text | ❌ | Category notes |
| **Category 3: Data Scientists / AI Developers** | | | |
| `data_scientist_count` | Enum(DataScientistCount) | ❌ | Team size |
| `data_scientist_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `data_scientist_notes` | Text | ❌ | Category notes |
| **Category 4: NVIDIA Certifications** | | | |
| `nvidia_certifications` | Enum(NVIDIACertificationLevel) | ❌ | Certification level |
| `nvidia_certifications_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `nvidia_certifications_notes` | Text | ❌ | Category notes |
| **Category 5: NVAIE / CUDA / SDK Adoption** | | | |
| `nvaie_adoption` | Enum(NVAIEAdoptionReadiness) | ❌ | Adoption readiness |
| `nvaie_adoption_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `nvaie_adoption_notes` | Text | ❌ | Category notes |
| **Category 6: Impact of CUDA/SDK** | | | |
| `cuda_sdk_impact` | Enum(CUDASDKImpact) | ❌ | Impact level |
| `cuda_sdk_impact_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `cuda_sdk_impact_notes` | Text | ❌ | Category notes |
| **Category 7: GPU Demand** | | | |
| `gpu_demand` | Enum(GPUDemand) | ❌ | Demand level |
| `gpu_demand_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `gpu_demand_notes` | Text | ❌ | Category notes |
| **Category 8: GPUs in Enterprise / Cloud** | | | |
| `gpu_type` | Enum(GPUType) | ❌ | GPU type/generation |
| `gpu_type_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `gpu_type_notes` | Text | ❌ | Category notes |
| **Category 9: Deployment @ Scale** | | | |
| `deployment_scale` | Enum(DeploymentScale) | ❌ | Deployment status |
| `deployment_scale_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `deployment_scale_notes` | Text | ❌ | Category notes |
| **Category 10: Government Programs** | | | |
| `govt_programs` | Enum(GovtProgramCount) | ❌ | Program participation |
| `govt_programs_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `govt_programs_notes` | Text | ❌ | Category notes |
| **Category 11: FEDRAMP / IL Certification** | | | |
| `fedramp_certification` | Enum(FEDRAMPCertification) | ❌ | Certification status |
| `fedramp_certification_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `fedramp_certification_notes` | Text | ❌ | Category notes |
| **Category 12: Willingness to Share** | | | |
| `willingness_to_share` | Enum(WillingnessToShare) | ❌ | Sharing willingness |
| `willingness_to_share_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `willingness_to_share_notes` | Text | ❌ | Category notes |
| **Category 13: Public Sector Contracts** | | | |
| `contract_value` | Enum(ContractValue) | ❌ | Contract ceiling |
| `contract_value_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `contract_value_notes` | Text | ❌ | Category notes |
| **Category 14: Start-up Funding** | | | |
| `startup_funding` | Enum(StartupFundingLevel) | ❌ | Funding level |
| `startup_funding_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `startup_funding_notes` | Text | ❌ | Category notes |
| **Category 15: Annual Revenue** | | | |
| `annual_revenue_level` | Enum(AnnualRevenueLevel) | ❌ | Revenue level |
| `annual_revenue_score` | Integer | ❌ | Score: 1, 5, or 10 |
| `annual_revenue_notes` | Text | ❌ | Category notes |
| **Calculated Fields** | | | |
| `total_score` | Integer | ❌ | Sum of all category scores (max 150) |
| **Metadata** | | | |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

**Business Rules:**
- Each scorecard is linked to a specific partner via `partner_id`
- Scores range from 1 (low) to 10 (high) with 5 being medium
- Each category has three scoring levels: 1, 5, or 10 points
- Total score is automatically calculated from all category scores (max 150 points)
- Multiple scorecards can be created for a partner to track progress over time
- Scorecards help prioritize partners for GenAI/Agentic AI engagement
- Assessment methodology adapted from HCLS team scorecard approach

**Scorecard Categories:**
1. **Needle-Moving Potential**: Use case impact (Common → Differentiated → Needle Moving)
2. **GenAI Journey Readiness**: Technology maturity (LLM/ChatBot → Reasoning/1 Agent → Team of Agents)
3. **Data Scientists/AI Developers**: Team size (1-10 → 10-100 → 100+)
4. **NVIDIA Certifications**: Program participation (None → 1 → 2+)
5. **NVAIE/CUDA/SDK Adoption**: Technology adoption (Aware → Limited → Extensive)
6. **CUDA/SDK Impact**: Business criticality (Minimal → Moderate → Critical)
7. **GPU Demand**: Resource requirements (Unknown → Moderate → Intensive)
8. **GPU Type**: Infrastructure level (None/Gaming → Hopper/Older → Blackwell)
9. **Deployment @ Scale**: Production status (Beta/POC → Small → Large)
10. **Government Programs**: Contract participation (None → Subcontractor → Prime)
11. **FEDRAMP/IL Certification**: Security clearance (Not yet → FEDRAMP → FEDRAMP+IL)
12. **Willingness to Share**: Partnership openness (Not willing → Minimal → Complete)
13. **Public Sector Contracts**: Contract value ($0-10M → $10-100M → $100M+)
14. **Start-up Funding**: Funding level ($0-50M → $50-100M → $100M+)
15. **Annual Revenue**: Revenue scale ($0-1M → $1-5M → $5M+)

---

## 🔗 **Table Relationships**

### **One-to-Many Relationships:**
- `partners` → `partner_competencies` (one partner can have many competencies)
- `partners` → `partner_software` (one partner can use many software components)
- `partners` → `genai_scorecards` (one partner can have many scorecard assessments over time)
- `customers` → `customer_software` (one customer can use many software components)
- `competencies` → `partner_competencies` (one competency can be held by many partners)
- `software_stack` → `partner_software` (one software component can be used by many partners)
- `software_stack` → `customer_software` (one software component can be used by many customers)
- `customers` → `customers` (self-referencing: one parent customer can have many sub-customers)

### **Many-to-Many Relationships:**
- **Partners ↔ Competencies**: Through `partner_competencies` table
- **Partners ↔ Software Stack**: Through `partner_software` table
- **Customers ↔ Software Stack**: Through `customer_software` table

---

## 📊 **Enums and Data Types**

### **PartnerType Enum:**
- `SOLUTION_PROVIDER` ("SP")
- `OEM` ("OEM")
- `SPECIALTY_OEM` ("Specialty OEM")
- `STORAGE` ("Storage")
- `ISV` ("ISV")
- `INCEPTION` ("Inception")
- `FEDERAL_SYSTEM_INTEGRATOR` ("FSI")
- `CLOUD` ("CSP")
- `DEFENSE_DISRUPTOR` ("Defense Disruptors")
- `GLOBAL_SYSTEM_INTEGRATOR` ("GSI")
- `SERVICE_DELIVERY_PARTNER` ("SDP")
- `DISTRIBUTION` ("Distribution")

### **PartnerTier Enum:**
- `ELITE` ("Elite")
- `PREFERRED` ("Preferred")
- `PARTNER` ("Partner")

### **CustomerType Enum:**
- `ENTERPRISE` ("Enterprise")
- `SMB` ("SMB")
- `STARTUP` ("Startup")
- `GOVERNMENT` ("Government")
- `EDUCATION` ("Education")
- `HEALTHCARE` ("Healthcare")

### **CompanySize Enum:**
- `SMALL` ("1-10")
- `MEDIUM` ("11-50")
- `LARGE` ("51-200")
- `ENTERPRISE` ("200+")

### **CompetencyLevel Enum:**
- `BEGINNER` ("Beginner")
- `INTERMEDIATE` ("Intermediate")
- `ADVANCED` ("Advanced")
- `EXPERT` ("Expert")

### **Industry Enum:**
- `ARCHITECTURE_ENGINEERING_CONSTRUCTION` ("Architecture, Engineering, Construction, and Operations")
- `AUTOMOTIVE` ("Automotive")
- `CONSUMER_INTERNET` ("Consumer Internet")
- `ENERGY` ("Energy")
- `FINANCIAL_SERVICES` ("Financial Services")
- `GAMING` ("Gaming")
- `HEALTHCARE_LIFE_SCIENCES` ("Healthcare and Life Sciences")
- `HIGHER_EDUCATION_RESEARCH` ("Higher Education and Research")
- `INDUSTRIAL_MANUFACTURING` ("Industrial and Manufacturing")
- `MEDIA_ENTERTAINMENT` ("Media and Entertainment")
- `PUBLIC_SECTOR` ("Public Sector")
- `RESTAURANTS_QUICK_SERVICE` ("Restaurants and Quick-Service")
- `RETAIL_CONSUMER_PACKAGED_GOODS` ("Retail and Consumer Packaged Goods")
- `ROBOTICS` ("Robotics")
- `SMART_CITIES_SPACES` ("Smart Cities and Spaces")
- `SUPERCOMPUTING` ("Supercomputing")
- `TELECOMMUNICATIONS` ("Telecommunications")

### **SoftwareUsageLevel Enum:**
- `PRIMARY` ("Primary")
- `SECONDARY` ("Secondary")
- `EVALUATING` ("Evaluating")
- `PLANNING` ("Planning")

### **EventType Enum:**
- `CONFERENCE` ("Conference")
- `WORKSHOP` ("Workshop")
- `WEBINAR` ("Webinar")
- `TRADE_SHOW` ("Trade Show")
- `TRAINING` ("Training")
- `MEETUP` ("Meetup")
- `SUMMIT` ("Summit")
- `EXPO` ("Expo")

### **ParticipationType Enum:**
- `ATTENDEE` ("Attendee")
- `SPONSOR` ("Sponsor")
- `EXHIBITOR` ("Exhibitor")
- `SPEAKER` ("Speaker")

### **RegistrationStatus Enum:**
- `REGISTERED` ("Registered")
- `CONFIRMED` ("Confirmed")
- `ATTENDED` ("Attended")
- `NO_SHOW` ("No-Show")
- `CANCELLED` ("Cancelled")

### **SponsorshipLevel Enum:**
- `PLATINUM` ("Platinum")
- `GOLD` ("Gold")
- `SILVER` ("Silver")
- `BRONZE` ("Bronze")
- `DIAMOND` ("Diamond")
- `PRESENTING` ("Presenting")

---

## 🔍 **Search and Analytics Requirements**

### **Hierarchical Customer Structure**

The customer table supports a hierarchical structure through the `parent_customer_id` field, enabling:

**Use Cases:**
- **Government hierarchies**: US Navy → San Diego Naval Base, Pearl Harbor Naval Base
- **Enterprise hierarchies**: Microsoft → Azure Division, Office Division
- **Educational hierarchies**: University of California → UC San Diego, UC Berkeley
- **Healthcare hierarchies**: Mayo Clinic → Mayo Clinic Rochester, Mayo Clinic Jacksonville

**Analytics Benefits:**
- **Industry aggregation**: Query parent customers to get total industry penetration
- **Revenue rollup**: Aggregate revenue across all sub-customers of a parent
- **Technology adoption**: Track software usage across entire customer organizations
- **Market analysis**: Understand customer footprint at organizational level

**Implementation:**
- Self-referencing foreign key relationship via `parent_customer_id`
- Denormalized ancestor columns for fast reporting up to 4 levels: `hierarchy_level`, `root_customer_id`, `level1_customer_id`, `level2_customer_id`, `level3_customer_id`
- Parent customers can have multiple sub-customers
- Sub-customers inherit industry classification from parent for analytics
- Intended practical depth: 0..3 (roots plus three descendant levels)

### **Customer Search:**
- **Name-based search**: Fuzzy matching on customer names
- **Industry lookup**: Search customers by industry to understand market penetration
- **Use case analysis**: Find customers by specific use cases
- **Hierarchical search**: Find all sub-customers of a parent organization using `level1_customer_id`..`level3_customer_id` or filter by `hierarchy_level`

### **Partner Search:**
- **Competency-based search**: Find partners by specific competencies and levels
- **Software stack filtering**: Find partners using specific NVIDIA software
- **Capability search**: Search by available demos, products, and framework alignment

### **Growth Analytics:**
- **Platform adoption metrics**: Track training numbers and developer counts
- **Revenue growth**: Monitor NVIDIA revenue growth across partners
- **Market expansion**: Track industry penetration and new market entry
- **Hierarchical customer analytics**: Aggregate metrics across parent-child customer relationships

---

## 🛡️ **Data Validation Rules**

### **Duplicate Prevention:**
- Email addresses must be unique across partners and customers
- Company names should be checked for duplicates (fuzzy matching)
- Partner/customer combinations should be validated

### **Data Integrity:**
- Revenue fields should be positive numbers
- Employee counts should be positive integers
- Dates should be valid and logical (e.g., partner_since < current_date)
- Competency levels should follow progression (Beginner → Expert)

### **Business Logic:**
- Partner tier should align with revenue and competency levels
- Software usage levels should be consistent with competency levels
- Industry classifications should be validated against standard categories

---

## 📈 **Future Enhancements**

### **Planned Features:**
- **Vector embeddings**: Re-enable pgvector for similarity search
- **Advanced analytics**: Dashboard for growth metrics and adoption trends
- **Integration APIs**: Connect with external systems (Salesforce, etc.)
- **Reporting engine**: Automated report generation
- **Data import/export**: CSV and API-based data management

### **Scalability Considerations:**
- **Indexing strategy**: Optimize for common search patterns
- **Partitioning**: Consider table partitioning for large datasets
- **Caching**: Implement Redis for frequently accessed data
- **Backup strategy**: Automated database backups and recovery

---

*Last Updated: October 2025*
*Version: 1.3 - Added Events and Event Attendance tables and enums*
