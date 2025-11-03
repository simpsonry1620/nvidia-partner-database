# Account Manager & Subscription System

## 📊 **System Overview**

The Account Manager & Subscription System extends the NVIDIA Partner Database to support account managers who can subscribe to different types of reports based on specific filters for customers or partners. This system enables personalized reporting and analytics for account managers based on their assigned territories and responsibilities.

### **Key Features:**
- **Account Manager Management**: Complete profiles with roles, territories, and performance metrics
- **Report Types**: Predefined report categories with configurable parameters
- **Flexible Subscriptions**: Account managers can subscribe to reports with custom filters
- **Relationship Management**: Many-to-many relationships between account managers and partners/customers
- **Filtered Reporting**: Advanced filtering by partners, customers, competencies, software, and geography
- **Delivery Management**: Configurable delivery formats, frequencies, and notification preferences

---

## 🗂️ **Database Schema**

### **Core Tables**

#### 1. **account_managers** - Account Manager Information
**Purpose**: Store comprehensive information about NVIDIA account managers including roles, territories, and performance metrics.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Account manager name |
| `email` | String(255) | ✅ | Unique email address |
| `phone` | String(50) | ❌ | Contact phone number |
| `role` | Enum(AccountManagerRole) | ✅ | Account manager role |
| `territory` | String(255) | ❌ | Geographic territory or market segment |
| `manager_since` | DateTime | ❌ | When they became an account manager |
| `office_location` | String(255) | ❌ | Office location |
| `timezone` | String(50) | ❌ | Timezone for scheduling |
| `total_partners_managed` | Integer | ❌ | Number of partners managed |
| `total_customers_managed` | Integer | ❌ | Number of customers managed |
| `preferred_report_frequency` | String(50) | ❌ | Default report frequency preference |
| `notification_preferences` | Text | ❌ | JSON string for notification settings |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

**Business Rules:**
- Email addresses must be unique across all account managers
- Role determines access levels and report permissions
- Territory helps with geographic filtering and assignment
- Performance metrics are automatically calculated based on relationships

#### 2. **reports** - Report Type Definitions
**Purpose**: Define different types of reports that account managers can subscribe to.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Unique report name |
| `report_type` | Enum(ReportType) | ✅ | Type of report |
| `description` | Text | ❌ | Report description |
| `parameters` | JSON | ❌ | Report parameters and filters |
| `default_frequency` | String(50) | ❌ | Default subscription frequency |
| `category` | String(100) | ❌ | Report category (Performance, Analytics, etc.) |
| `complexity_level` | String(50) | ❌ | Complexity level (Basic, Advanced, Expert) |
| `requires_special_permission` | Boolean | ❌ | Whether special permission is required |
| `max_subscribers` | Integer | ❌ | Optional limit on subscribers |
| `estimated_generation_time` | Integer | ❌ | Estimated generation time in seconds |
| `output_formats` | JSON | ❌ | Available output formats |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

**Business Rules:**
- Report names must be unique
- Parameters are stored as JSON for flexibility
- Complexity levels determine access permissions
- Output formats are configurable per report type

#### 3. **subscriptions** - Account Manager Report Subscriptions
**Purpose**: Manage the relationship between account managers and reports with filtering capabilities.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `account_manager_id` | Integer | ✅ | Foreign key to account_managers.id |
| `report_id` | Integer | ✅ | Foreign key to reports.id |
| `frequency` | Enum(SubscriptionFrequency) | ✅ | Subscription frequency |
| `status` | Enum(SubscriptionStatus) | ✅ | Subscription status |
| `partner_filters` | JSON | ❌ | Partner-specific filters |
| `customer_filters` | JSON | ❌ | Customer-specific filters |
| `competency_filters` | JSON | ❌ | Competency-based filters |
| `software_filters` | JSON | ❌ | Software usage filters |
| `geographic_filters` | JSON | ❌ | Geographic filters |
| `custom_filters` | JSON | ❌ | Additional custom filters |
| `delivery_email` | String(255) | ❌ | Override delivery email |
| `delivery_format` | String(50) | ❌ | Preferred delivery format |
| `include_attachments` | Boolean | ❌ | Whether to include attachments |
| `next_generation_date` | DateTime | ❌ | Next scheduled generation |
| `last_generated_date` | DateTime | ❌ | Last generation timestamp |
| `last_generated_file_path` | String(500) | ❌ | Path to last generated file |
| `notify_on_generation` | Boolean | ❌ | Notify on successful generation |
| `notify_on_failure` | Boolean | ❌ | Notify on generation failure |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

**Business Rules:**
- Each subscription can have multiple filter types
- Filter criteria are stored as JSON for maximum flexibility
- Delivery settings can override account manager defaults
- Generation dates are automatically calculated based on frequency

### **Relationship Tables**

#### 4. **account_manager_partners** - Account Manager-Partner Relationships
**Purpose**: Manage many-to-many relationships between account managers and partners.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `account_manager_id` | Integer | ✅ | Foreign key to account_managers.id |
| `partner_id` | Integer | ✅ | Foreign key to partners.id |
| `is_primary` | Boolean | ❌ | Whether this is the primary account manager |
| `assignment_date` | DateTime | ✅ | When the relationship was established |
| `responsibilities` | Text | ❌ | Specific responsibilities |
| `notes` | Text | ❌ | Additional relationship notes |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

#### 5. **account_manager_customers** - Account Manager-Customer Relationships
**Purpose**: Manage many-to-many relationships between account managers and customers.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `account_manager_id` | Integer | ✅ | Foreign key to account_managers.id |
| `customer_id` | Integer | ✅ | Foreign key to customers.id |
| `is_primary` | Boolean | ❌ | Whether this is the primary account manager |
| `assignment_date` | DateTime | ✅ | When the relationship was established |
| `responsibilities` | Text | ❌ | Specific responsibilities |
| `notes` | Text | ❌ | Additional relationship notes |
| `created_at` | DateTime | ✅ | Record creation timestamp |
| `updated_at` | DateTime | ✅ | Record update timestamp |
| `is_active` | Boolean | ✅ | Soft delete flag |

---

## 🔗 **Table Relationships**

### **One-to-Many Relationships:**
- `account_managers` → `subscriptions` (one account manager can have many subscriptions)
- `reports` → `subscriptions` (one report can have many subscribers)
- `account_managers` → `account_manager_partners` (one account manager can manage many partners)
- `account_managers` → `account_manager_customers` (one account manager can manage many customers)

### **Many-to-Many Relationships:**
- **Account Managers ↔ Partners**: Through `account_manager_partners` table
- **Account Managers ↔ Customers**: Through `account_manager_customers` table

---

## 📊 **Enums and Data Types**

### **AccountManagerRole Enum:**
- `SENIOR_ACCOUNT_MANAGER` ("Senior Account Manager")
- `ACCOUNT_MANAGER` ("Account Manager")
- `ASSOCIATE_ACCOUNT_MANAGER` ("Associate Account Manager")
- `PARTNER_ACCOUNT_MANAGER` ("Partner Account Manager")
- `CUSTOMER_SUCCESS_MANAGER` ("Customer Success Manager")

### **ReportType Enum:**
- `PARTNER_PERFORMANCE` ("Partner Performance")
- `CUSTOMER_ANALYTICS` ("Customer Analytics")
- `COMPETENCY_ANALYSIS` ("Competency Analysis")
- `SOFTWARE_ADOPTION` ("Software Adoption")
- `REVENUE_ANALYSIS` ("Revenue Analysis")
- `INDUSTRY_FOCUS` ("Industry Focus")
- `GROWTH_METRICS` ("Growth Metrics")
- `MARKET_PENETRATION` ("Market Penetration")
- `TECHNOLOGY_ADOPTION` ("Technology Adoption")
- `CUSTOMER_HIERARCHY` ("Customer Hierarchy")

### **SubscriptionFrequency Enum:**
- `DAILY` ("Daily")
- `WEEKLY` ("Weekly")
- `MONTHLY` ("Monthly")
- `QUARTERLY` ("Quarterly")
- `YEARLY` ("Yearly")
- `ON_DEMAND` ("On Demand")

### **SubscriptionStatus Enum:**
- `ACTIVE` ("Active")
- `PAUSED` ("Paused")
- `CANCELLED` ("Cancelled")
- `EXPIRED` ("Expired")

---

## 🔍 **Filter System**

### **Partner Filters (JSON):**
```json
{
  "partner_types": ["SP", "OEM", "ISV"],
  "tiers": ["Elite", "Preferred"],
  "specializations": ["AI", "Compute"],
  "revenue_range": {"min": 10, "max": 100},
  "employee_count_range": {"min": 50, "max": 500},
  "countries": ["US", "Canada"],
  "partner_since_range": {"start": "2020-01-01", "end": "2023-12-31"}
}
```

### **Customer Filters (JSON):**
```json
{
  "industries": ["Healthcare", "Financial Services"],
  "customer_types": ["Enterprise", "Government"],
  "company_sizes": ["LARGE", "ENTERPRISE"],
  "use_cases": ["AI Training", "Inference"],
  "technologies": ["CUDA", "TensorRT"],
  "revenue_range": {"min": 100, "max": 1000},
  "countries": ["US", "UK"],
  "customer_since_range": {"start": "2020-01-01", "end": "2023-12-31"}
}
```

### **Competency Filters (JSON):**
```json
{
  "competencies": ["AI", "Compute", "Visualization"],
  "levels": ["Advanced", "Expert"],
  "competency_count_range": {"min": 3, "max": 10}
}
```

### **Software Filters (JSON):**
```json
{
  "software": ["CUDA", "TensorRT", "Omniverse"],
  "usage_levels": ["Primary", "Secondary"],
  "software_count_range": {"min": 2, "max": 8}
}
```

### **Geographic Filters (JSON):**
```json
{
  "countries": ["US", "Canada", "UK"],
  "regions": ["West Coast", "East Coast"],
  "states": ["California", "New York"],
  "cities": ["San Francisco", "New York"]
}
```

---

## 📈 **Use Cases and Examples**

### **Example 1: Partner Performance Report**
**Account Manager**: Sarah Johnson (Senior Account Manager)
**Report**: Partner Performance Report
**Filters**: 
- Partner Types: SP, OEM
- Tiers: Elite, Preferred
- Territories: West Coast
- Competencies: AI, Compute (Advanced+)

**Subscription**: Monthly delivery, PDF format, email notifications

### **Example 2: Customer Analytics Report**
**Account Manager**: Mike Chen (Customer Success Manager)
**Report**: Customer Analytics Report
**Filters**:
- Industries: Healthcare, Financial Services
- Customer Types: Enterprise
- Use Cases: AI Training, Inference
- Geographic: US, Canada

**Subscription**: Quarterly delivery, Excel format, with attachments

### **Example 3: Software Adoption Report**
**Account Manager**: Lisa Rodriguez (Partner Account Manager)
**Report**: Software Adoption Report
**Filters**:
- Software: CUDA, TensorRT, Omniverse
- Usage Levels: Primary, Secondary
- Partner Types: ISV, SP
- Competencies: AI, Compute

**Subscription**: Weekly delivery, CSV format, failure notifications only

---

## 🛡️ **Business Rules and Validation**

### **Subscription Rules:**
- Account managers can only subscribe to reports they have permission for
- Filter combinations must be valid and logical
- Delivery frequencies must be appropriate for report type
- Geographic filters must align with account manager territory

### **Relationship Rules:**
- Each partner/customer can have multiple account managers
- Only one account manager can be primary per partner/customer
- Assignment dates must be logical (not in the future)
- Inactive account managers cannot have new assignments

### **Report Generation Rules:**
- Reports are generated based on subscription frequency
- Failed generations are retried with exponential backoff
- Generated files are stored with appropriate naming conventions
- Notifications are sent based on subscription settings

---

## 📊 **Analytics and Reporting**

### **Account Manager Performance Metrics:**
- Number of partners/customers managed
- Report subscription counts and types
- Report generation success rates
- Territory coverage and effectiveness

### **Subscription Analytics:**
- Most popular report types
- Filter usage patterns
- Delivery format preferences
- Generation frequency analysis

### **System Health Metrics:**
- Report generation queue status
- Average generation times
- Failed generation rates
- Storage usage for generated reports

---

## 🔮 **Future Enhancements**

### **Planned Features:**
- **Advanced Filtering**: AI-powered filter suggestions
- **Report Templates**: Customizable report templates
- **Real-time Notifications**: Webhook and push notifications
- **Report Scheduling**: Advanced scheduling with business hours
- **Multi-language Support**: Internationalization for reports
- **Mobile App**: Mobile access to subscription management

### **Integration Opportunities:**
- **Email Systems**: Integration with Outlook, Gmail
- **Calendar Systems**: Integration with calendar for scheduling
- **CRM Systems**: Integration with Salesforce, HubSpot
- **BI Tools**: Integration with Tableau, Power BI
- **Cloud Storage**: Integration with AWS S3, Google Cloud Storage

---

*Last Updated: December 2024*
*Version: 1.0*
