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
| `annual_revenue` | Float | ❌ | Total company annual revenue |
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

### Team of Four — Employees and Assignments

- Enum `teamrole`: 'ACCOUNT_PIC', 'SALES_OWNER', 'DEVREL_OWNER', 'INCEPTION_OWNER', 'SA_DEVTECH_OWNER'
- Table `nvidia_employees`:
  - `id`, `name(255) NOT NULL`, `title(255)`, `organization(255)`, `is_active` (default TRUE), `created_at`, `updated_at`
  - Indexes: `ix_nvidia_employees_active`, functional index on `LOWER(name)`
- Table `nvidia_employee_assignments`:
  - `id`, `employee_id` FK, `partner_id` FK, `customer_id` FK, `team_role teamrole NOT NULL`, `is_active` (default TRUE), `assigned_at`, `assigned_by_employee_id` FK, `responsibilities` TEXT, `notes` TEXT, `created_at`, `updated_at`
  - CHECK `((partner_id IS NOT NULL)::int + (customer_id IS NOT NULL)::int) = 1`
  - Partial unique indexes: `(partner_id, team_role) WHERE partner_id IS NOT NULL AND is_active IS TRUE`, `(customer_id, team_role) WHERE customer_id IS NOT NULL AND is_active IS TRUE`
  - Helpful indexes: `(employee_id, team_role) WHERE is_active IS TRUE`, `(partner_id, employee_id) WHERE partner_id IS NOT NULL AND is_active IS TRUE`, `(customer_id, employee_id) WHERE customer_id IS NOT NULL AND is_active IS TRUE`
- Compatibility views: `v_account_manager_partners`, `v_account_manager_customers`

Backfill (non-blocking):
- Seed `nvidia_employees` from distinct names in `partners.account_owner`, `partners.sa_owner`, `account_managers.name` (case-insensitive dedupe)
- Create partner assignments for `ACCOUNT_PIC` and `SA_DEVTECH_OWNER` if none active exists for that partner/role

API:
- `GET /api/v1/nvidia-employees?name=` → search by name
- `GET /api/v1/partners/{id}/team-of-four` → role→employee mapping
- `PUT /api/v1/partners/{id}/team-of-four` → idempotent upsert per role
- `GET /api/v1/nvidia-employees/{employee_id}/partners?roles=ANY|comma&active_only=true` → partners by employee/roles
- `GET /api/v1/partners?owner_id|owner_name&roles=ANY` → filter partners by owner roles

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
- `DISTRIBUTION` ("Distribution")
- `ENERGY` ("Energy")
- `FINANCIAL_SERVICES` ("Financial Services")
- `GAMING` ("Gaming")
- `GENERAL_INDEPENDENT_SOFTWARE_VENDOR` ("General Independent Software Vendor")
- `GLOBAL_PUBLIC_SECTOR` ("Global Public Sector")
- `HEALTHCARE_LIFE_SCIENCES` ("Healthcare and Life Sciences")
- `INDUSTRIAL_MANUFACTURING` ("Industrial and Manufacturing")
- `MEDIA_ENTERTAINMENT` ("Media and Entertainment")
- `OEM` ("OEM")
- `US_PUBLIC_SECTOR` ("US Public Sector")
- `RESTAURANTS_QUICK_SERVICE` ("Restaurants and Quick Service")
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
*Version: 1.4 - Added Team-of-Four employees and assignments schema and APIs*
