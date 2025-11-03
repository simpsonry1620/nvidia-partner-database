# Database Schema Request: Event Tracking Tables

**Date**: October 9, 2025  
**Request ID**: DB-006  
**Priority**: Medium  
**Requester**: Admin Portal Team

---

## Executive Summary

We are requesting the creation of two new tables (`events` and `event_attendance`) to track customer and partner participation in NVIDIA events, conferences, webinars, and workshops. This will enable comprehensive event management, attendance tracking, sponsorship management, and event analytics.

---

## Business Justification

### Why This Is Needed

1. **Event ROI Tracking**: Track which customers/partners attend events, sponsor, exhibit, or speak
2. **Engagement Analytics**: Measure customer/partner engagement through event participation
3. **Relationship Management**: Understand touchpoints and interactions through event history
4. **Sponsorship Management**: Track sponsorship levels and exhibitor participation
5. **Data-Driven Decisions**: Analyze event effectiveness and participation trends

### Expected Impact

- Centralized event attendance tracking for both customers and partners
- Improved visibility into customer/partner engagement
- Better event planning through historical data analysis
- Enhanced account management with event participation context

---

## Technical Specifications

### Table 1: `events`

**Purpose**: Store information about NVIDIA events, conferences, workshops, and webinars.

```sql
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    event_code VARCHAR(100) UNIQUE,
    description TEXT,
    event_type VARCHAR(100) NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP NOT NULL,
    location VARCHAR(255),
    venue VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    is_virtual BOOLEAN NOT NULL DEFAULT false,
    expected_attendees INTEGER,
    actual_attendees INTEGER,
    website_url VARCHAR(500),
    registration_url VARCHAR(500),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX ix_events_id ON events(id);
CREATE INDEX ix_events_event_code ON events(event_code);
CREATE INDEX ix_events_start_date ON events(start_date);
CREATE INDEX ix_events_event_type ON events(event_type);
```

**Field Descriptions:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Event name (e.g., "GTC 2025") |
| `event_code` | String(100) | ❌ | Unique event code (e.g., "GTC2025") |
| `description` | Text | ❌ | Event description and details |
| `event_type` | String(100) | ✅ | Type: Conference, Workshop, Webinar, Trade Show, etc. |
| `start_date` | Timestamp | ✅ | Event start date and time |
| `end_date` | Timestamp | ✅ | Event end date and time |
| `location` | String(255) | ❌ | Physical location description |
| `venue` | String(255) | ❌ | Venue name |
| `city` | String(100) | ❌ | City |
| `state` | String(100) | ❌ | State/Province |
| `country` | String(100) | ❌ | Country |
| `is_virtual` | Boolean | ✅ | Whether event is virtual/online (default: false) |
| `expected_attendees` | Integer | ❌ | Expected number of attendees |
| `actual_attendees` | Integer | ❌ | Actual number of attendees |
| `website_url` | String(500) | ❌ | Event website URL |
| `registration_url` | String(500) | ❌ | Registration page URL |
| `created_at` | Timestamptz | ✅ | Record creation timestamp |
| `updated_at` | Timestamptz | ✅ | Last update timestamp |

---

### Table 2: `event_attendance`

**Purpose**: Unified table to track both customer and partner participation in events at an organizational level.

```sql
CREATE TABLE event_attendance (
    id SERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    customer_id INTEGER REFERENCES customers(id) ON DELETE SET NULL,
    partner_id INTEGER REFERENCES partners(id) ON DELETE SET NULL,
    company_name VARCHAR(255) NOT NULL,
    participation_type VARCHAR(100) NOT NULL,
    registration_status VARCHAR(50) NOT NULL,
    registered INTEGER,
    attended INTEGER,
    sponsorship_level VARCHAR(100),
    booth_number VARCHAR(50),
    booth_size VARCHAR(50),
    exhibit_category VARCHAR(100),
    sessions_attended VARCHAR[] DEFAULT ARRAY[]::VARCHAR[],
    meetings_scheduled INTEGER,
    notes TEXT,
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes
CREATE INDEX ix_event_attendance_id ON event_attendance(id);
CREATE INDEX ix_event_attendance_event_id ON event_attendance(event_id);
CREATE INDEX ix_event_attendance_customer_id ON event_attendance(customer_id);
CREATE INDEX ix_event_attendance_partner_id ON event_attendance(partner_id);
CREATE INDEX ix_event_attendance_company_name ON event_attendance(company_name);
CREATE INDEX ix_event_attendance_participation_type ON event_attendance(participation_type);
CREATE INDEX ix_event_attendance_registration_status ON event_attendance(registration_status);
CREATE INDEX ix_event_attendance_event_customer ON event_attendance(event_id, customer_id) WHERE customer_id IS NOT NULL;
CREATE INDEX ix_event_attendance_event_partner ON event_attendance(event_id, partner_id) WHERE partner_id IS NOT NULL;
```

**Field Descriptions:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `event_id` | Integer | ✅ | Foreign key to events table |
| `customer_id` | Integer | ❌ | Foreign key to customers table (nullable) |
| `partner_id` | Integer | ❌ | Foreign key to partners table (nullable) |
| `company_name` | String(255) | ✅ | Company/agency name (for display & fuzzy matching) |
| `participation_type` | String(100) | ✅ | Values: "Attendee", "Sponsor", "Exhibitor", "Speaker" |
| `registration_status` | String(50) | ✅ | Values: "Registered", "Confirmed", "Attended", "No-Show", "Cancelled" |
| `registered` | Integer | ❌ | Number of people from company registered |
| `attended` | Integer | ❌ | Number of people from company who attended |
| `sponsorship_level` | String(100) | ❌ | Values: "Platinum", "Gold", "Silver", "Bronze" (if sponsor) |
| `booth_number` | String(50) | ❌ | Booth/stand number (if exhibitor) |
| `booth_size` | String(50) | ❌ | Booth size: "10x10", "20x20", etc. |
| `exhibit_category` | String(100) | ❌ | Category of exhibit |
| `sessions_attended` | String[] | ❌ | Array of session names/IDs attended |
| `meetings_scheduled` | Integer | ❌ | Number of meetings scheduled |
| `notes` | Text | ❌ | Additional notes |
| `is_active` | Boolean | ✅ | Whether record is active (default: true) |
| `created_at` | Timestamptz | ✅ | Record creation timestamp |
| `updated_at` | Timestamptz | ✅ | Last update timestamp |

---

## Design Rationale

### 1. Unified Event Attendance Table
We chose a single `event_attendance` table for both customers and partners (rather than separate tables) because:
- Reduces schema duplication
- Simplifies queries and API design
- Supports flexible data ingestion from external registration systems
- Allows unlinked company records for later matching

### 2. Organizational-Level Tracking
We track company/agency participation (not individual attendees) because:
- Matches the use case of tracking organizations, not individuals
- `registered` and `attended` fields store headcounts
- Better suited for enterprise organizations and government agencies

### 3. Optional Foreign Keys with Company Name
Both `customer_id` and `partner_id` are nullable, but `company_name` is always required because:
- Supports importing registration reports from external sources
- Enables fuzzy matching workflow: import first, link later
- Maintains data quality even if FK relationships break
- Allows for gradual data cleanup and linking

### 4. Session Tracking as Array
`sessions_attended` is a string array rather than a separate table because:
- Simpler implementation for initial release
- Flexible enough for current needs (can store session names or IDs)
- Can be normalized to a separate sessions table in the future if needed

---

## Sample Data

### Sample Event Record

```sql
INSERT INTO events (
    name, event_code, description, event_type, start_date, end_date,
    city, state, country, is_virtual, expected_attendees
) VALUES (
    'GTC 2025',
    'GTC2025',
    'NVIDIA GPU Technology Conference - The premier AI and technology event',
    'Conference',
    '2025-03-17 09:00:00',
    '2025-03-21 17:00:00',
    'San Jose',
    'CA',
    'USA',
    false,
    10000
);
```

### Sample Attendance Records

```sql
-- Customer as sponsor
INSERT INTO event_attendance (
    event_id, customer_id, company_name, participation_type,
    registration_status, registered, attended, sponsorship_level
) VALUES (
    1, 6657, 'Acme Corporation', 'Sponsor',
    'Attended', 45, 43, 'Platinum'
);

-- Partner as exhibitor
INSERT INTO event_attendance (
    event_id, partner_id, company_name, participation_type,
    registration_status, registered, attended, booth_number, booth_size
) VALUES (
    1, 1234, 'TechPartner Solutions Inc.', 'Exhibitor',
    'Attended', 25, 24, 'A-105', '10x10'
);

-- Unlinked company (for later matching)
INSERT INTO event_attendance (
    event_id, company_name, participation_type,
    registration_status, registered
) VALUES (
    1, 'Unknown Startup Inc.', 'Attendee',
    'Registered', 5
);
```

---

## Validation Rules

### Data Constraints

1. **Event Dates**: `start_date` must be before `end_date`
2. **Foreign Keys**: 
   - `event_id` must reference existing event (required)
   - `customer_id` and `partner_id` are optional (at least one OR company_name must be set)
3. **Headcount**: `attended` should not exceed `registered` (business logic, not DB constraint)
4. **Participation Type**: Should be one of: "Attendee", "Sponsor", "Exhibitor", "Speaker"
5. **Registration Status**: Should be one of: "Registered", "Confirmed", "Attended", "No-Show", "Cancelled"

### Foreign Key Behavior

- `event_id` → `events.id`: ON DELETE CASCADE (if event deleted, remove attendance records)
- `customer_id` → `customers.id`: ON DELETE SET NULL (preserve attendance record if customer deleted)
- `partner_id` → `partners.id`: ON DELETE SET NULL (preserve attendance record if partner deleted)

---

## Common Queries We'll Use

### 1. Get All Upcoming Events
```sql
SELECT * FROM events
WHERE start_date >= NOW()
ORDER BY start_date ASC;
```

### 2. Get Event Attendance Summary
```sql
SELECT
    e.name,
    COUNT(*) as total_companies,
    SUM(ea.registered) as total_registered,
    SUM(ea.attended) as total_attended,
    COUNT(*) FILTER (WHERE ea.customer_id IS NOT NULL) as customers,
    COUNT(*) FILTER (WHERE ea.partner_id IS NOT NULL) as partners
FROM events e
LEFT JOIN event_attendance ea ON e.id = ea.event_id
WHERE e.id = 1
GROUP BY e.id, e.name;
```

### 3. Get Customer's Event History
```sql
SELECT
    e.name,
    e.start_date,
    ea.participation_type,
    ea.registered,
    ea.attended,
    ea.sponsorship_level
FROM event_attendance ea
JOIN events e ON ea.event_id = e.id
WHERE ea.customer_id = 6657
  AND ea.is_active = true
ORDER BY e.start_date DESC;
```

### 4. Get Unlinked Companies (for Fuzzy Matching)
```sql
SELECT
    ea.id,
    ea.company_name,
    e.name as event_name,
    ea.participation_type
FROM event_attendance ea
JOIN events e ON ea.event_id = e.id
WHERE ea.customer_id IS NULL
  AND ea.partner_id IS NULL
  AND ea.is_active = true
ORDER BY ea.company_name;
```

---

## Testing Plan

### Phase 1: Schema Verification
1. ✅ Verify both tables exist in database
2. ✅ Verify all columns have correct data types
3. ✅ Verify all indexes are created
4. ✅ Verify foreign key constraints are in place

### Phase 2: Basic CRUD Operations
1. ✅ Create event record
2. ✅ Read event record
3. ✅ Update event record
4. ✅ Create event attendance record (with customer_id)
5. ✅ Create event attendance record (with partner_id)
6. ✅ Create event attendance record (unlinked, company_name only)
7. ✅ Read attendance records for an event
8. ✅ Update attendance record
9. ✅ Soft delete attendance record (set is_active = false)

### Phase 3: Complex Queries
1. ✅ Get events with attendance counts
2. ✅ Get customer's event history
3. ✅ Get partner's event history
4. ✅ Get unlinked attendance records for fuzzy matching
5. ✅ Get event statistics (sponsors, exhibitors, attendance)

### Phase 4: Edge Cases
1. ✅ Handle events with no attendees
2. ✅ Handle attendance with both customer_id and company_name set
3. ✅ Handle attendance with sessions_attended array
4. ✅ Verify cascade delete (deleting event removes attendance records)
5. ✅ Verify set null (deleting customer/partner preserves attendance)

---

## Rollback Plan

If issues are discovered after implementation:

1. **Immediate Rollback**: Drop tables in reverse order
   ```sql
   DROP TABLE IF EXISTS event_attendance CASCADE;
   DROP TABLE IF EXISTS events CASCADE;
   ```

2. **Partial Rollback**: If only one table has issues
   - Fix the problematic table schema
   - Migrate existing data if any

3. **Frontend Handling**: Our application will gracefully handle missing tables
   - Event tracking features will be temporarily disabled
   - Existing functionality (customers, partners) remains unaffected

---

## Migration Strategy

### For Production Deployment

1. **Pre-Deployment**:
   - ✅ Review schema with DBA team
   - ✅ Ensure backup of database before migration
   - ✅ Schedule maintenance window if needed

2. **Deployment**:
   - ✅ Run CREATE TABLE statements for `events`
   - ✅ Run CREATE TABLE statements for `event_attendance`
   - ✅ Create all indexes
   - ✅ Verify tables and indexes exist

3. **Post-Deployment**:
   - ✅ Run smoke tests (insert/read/update test records)
   - ✅ Verify foreign key constraints work correctly
   - ✅ Monitor performance of indexed queries
   - ✅ Notify application team to update Prisma client

---

## Dependencies

### Existing Tables Referenced

- `customers` - Foreign key from `event_attendance.customer_id`
- `partners` - Foreign key from `event_attendance.partner_id`

### No Breaking Changes

- This is a **net new feature** with no modifications to existing tables
- No impact on existing customer or partner functionality
- Event tracking features are entirely additive

---

## Timeline

| Phase | Estimated Time | Notes |
|-------|----------------|-------|
| **Schema Review** | 1-2 days | DBA team reviews this document |
| **Implementation** | 2-3 days | DBA team creates tables in dev/staging |
| **Testing (Dev)** | 2-3 days | Application team tests against dev DB |
| **Production Deployment** | 1 day | Coordinate deployment window |
| **Post-Deployment Verification** | 1 day | Verify production functionality |

**Total Estimated Timeline**: 7-11 days

---

## Questions for Database Team

1. **Indexes**: Are the proposed indexes sufficient for expected query patterns? Any recommendations?
2. **Array Fields**: Any concerns with `sessions_attended` as VARCHAR[] array field?
3. **Partitioning**: Should we consider partitioning `event_attendance` by year as data grows?
4. **Constraints**: Should we add any CHECK constraints (e.g., start_date < end_date)?
5. **Triggers**: Do you recommend any triggers for `updated_at` timestamp management?

---

## Contact Information

**Application Team Contact**: Admin Portal Team  
**Documentation Reference**: `/docs/EVENT_TRACKING_SYSTEM_DESIGN.md`  
**Questions/Clarifications**: [Contact channel]

---

## Appendix: Full DDL Script

```sql
-- ================================================
-- Event Tracking Tables DDL
-- Version: 1.0
-- Date: October 9, 2025
-- ================================================

-- Table 1: events
-- ------------------------------------------------
CREATE TABLE events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    event_code VARCHAR(100) UNIQUE,
    description TEXT,
    event_type VARCHAR(100) NOT NULL,
    start_date TIMESTAMP NOT NULL,
    end_date TIMESTAMP NOT NULL,
    location VARCHAR(255),
    venue VARCHAR(255),
    city VARCHAR(100),
    state VARCHAR(100),
    country VARCHAR(100),
    is_virtual BOOLEAN NOT NULL DEFAULT false,
    expected_attendees INTEGER,
    actual_attendees INTEGER,
    website_url VARCHAR(500),
    registration_url VARCHAR(500),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for events
CREATE INDEX ix_events_id ON events(id);
CREATE INDEX ix_events_event_code ON events(event_code);
CREATE INDEX ix_events_start_date ON events(start_date);
CREATE INDEX ix_events_event_type ON events(event_type);

-- Table 2: event_attendance
-- ------------------------------------------------
CREATE TABLE event_attendance (
    id SERIAL PRIMARY KEY,
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    customer_id INTEGER REFERENCES customers(id) ON DELETE SET NULL,
    partner_id INTEGER REFERENCES partners(id) ON DELETE SET NULL,
    company_name VARCHAR(255) NOT NULL,
    participation_type VARCHAR(100) NOT NULL,
    registration_status VARCHAR(50) NOT NULL,
    registered INTEGER,
    attended INTEGER,
    sponsorship_level VARCHAR(100),
    booth_number VARCHAR(50),
    booth_size VARCHAR(50),
    exhibit_category VARCHAR(100),
    sessions_attended VARCHAR[] DEFAULT ARRAY[]::VARCHAR[],
    meetings_scheduled INTEGER,
    notes TEXT,
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for event_attendance
CREATE INDEX ix_event_attendance_id ON event_attendance(id);
CREATE INDEX ix_event_attendance_event_id ON event_attendance(event_id);
CREATE INDEX ix_event_attendance_customer_id ON event_attendance(customer_id);
CREATE INDEX ix_event_attendance_partner_id ON event_attendance(partner_id);
CREATE INDEX ix_event_attendance_company_name ON event_attendance(company_name);
CREATE INDEX ix_event_attendance_participation_type ON event_attendance(participation_type);
CREATE INDEX ix_event_attendance_registration_status ON event_attendance(registration_status);
CREATE INDEX ix_event_attendance_event_customer ON event_attendance(event_id, customer_id) WHERE customer_id IS NOT NULL;
CREATE INDEX ix_event_attendance_event_partner ON event_attendance(event_id, partner_id) WHERE partner_id IS NOT NULL;

-- ================================================
-- End of DDL Script
-- ================================================
```

---

## Implementation TODO List

### Phase 1: Database Models & Enums (Backend)
- [x] **Create/Update Enum Definitions** (`app/models/enums.py`)
  - [x] Create `EventType` enum: Conference, Workshop, Webinar, Trade Show, etc.
  - [x] Create `ParticipationType` enum: Attendee, Sponsor, Exhibitor, Speaker
  - [x] Create `RegistrationStatus` enum: Registered, Confirmed, Attended, No-Show, Cancelled
  - [x] Create `SponsorshipLevel` enum: Platinum, Gold, Silver, Bronze
  - [x] Create `BoothSize` enum: 10x10, 10x20, 20x20, 20x30, etc.

- [x] **Create SQLAlchemy Model for Events** (`app/models/event.py`)
  - [x] Define `Event` model with all required fields
  - [x] Add `id`, `created_at`, `updated_at` (per schema standards)
  - [x] Add `is_active` field for soft deletes (per schema standards)
  - [x] Set up proper column types (VARCHAR lengths, TEXT, INTEGER, BOOLEAN, TIMESTAMP)
  - [x] Add unique constraint on `event_code`
  - [x] Define relationship to `event_attendance` table
  - [x] Add validation: `start_date` must be before `end_date`

- [x] **Create SQLAlchemy Model for Event Attendance** (`app/models/event_attendance.py`)
  - [x] Define `EventAttendance` model with all required fields
  - [x] Add foreign key relationships: `event_id`, `customer_id`, `partner_id`
  - [x] Set up cascade behavior: ON DELETE CASCADE for events, SET NULL for customers/partners
  - [x] Add nullable foreign keys for `customer_id` and `partner_id`
  - [x] Add `sessions_attended` as ARRAY type (PostgreSQL)
  - [x] Define relationships to Events, Customers, Partners tables
  - [x] Add indexes for efficient querying

### Phase 2: Database Migration (Backend)
- [x] **Create Alembic Migration**
  - [x] Run: `docker exec -it nvidia-partner-app alembic revision --autogenerate -m "Add events and event_attendance tables"`
  - [x] Review generated migration file in `alembic/versions/`
  - [x] Verify both tables are included
  - [x] Verify all indexes are included
  - [x] Verify foreign key constraints are correct
  - [x] Test migration on development database: `docker exec -it nvidia-partner-app alembic upgrade head`
  - [x] Verify tables exist: `docker exec -it nvidia-partner-postgres psql -U postgres -d nvidia_partner_db -c "\dt"`

### Phase 3: API Schemas (Backend)
- [x] **Create Pydantic Schemas** (`app/api/schemas.py` or separate `app/api/schemas/events.py`)
  - [x] Create `EventBase` schema with required fields
  - [x] Create `EventCreate` schema for POST requests
  - [x] Create `EventUpdate` schema for PUT/PATCH requests
  - [x] Create `EventResponse` schema for GET responses
  - [x] Create `EventAttendanceBase` schema
  - [x] Create `EventAttendanceCreate` schema
  - [x] Create `EventAttendanceUpdate` schema
  - [x] Create `EventAttendanceResponse` schema with joined data
  - [x] Add validation: `start_date < end_date`
  - [x] Add validation: `attended <= registered` (business logic)
  - [x] Ensure proper enum typing (not strings)

### Phase 4: API Endpoints (Backend)
- [x] **Create Events CRUD API** (`app/api/events.py`)
  - [x] `POST /events` - Create new event
  - [x] `GET /events` - List all events with pagination and filters
  - [x] `GET /events/{id}` - Get single event by ID
  - [x] `PUT /events/{id}` - Update event
  - [x] `PATCH /events/{id}` - Partial update event
  - [x] `DELETE /events/{id}` - Soft delete event (set `is_active = false`)
  - [x] `GET /events/upcoming` - Get upcoming events (start_date >= NOW)
  - [x] `GET /events/{id}/attendance` - Get all attendance records for an event
  - [x] `GET /events/{id}/statistics` - Get event statistics (registered, attended, sponsors, exhibitors)

- [x] **Create Event Attendance CRUD API** (`app/api/event_attendance.py`)
  - [x] `POST /event-attendance` - Create attendance record
  - [x] `GET /event-attendance` - List all attendance records with filters
  - [x] `GET /event-attendance/{id}` - Get single attendance record
  - [x] `PUT /event-attendance/{id}` - Update attendance record
  - [x] `PATCH /event-attendance/{id}` - Partial update attendance record
  - [x] `DELETE /event-attendance/{id}` - Soft delete attendance record
  - [x] `GET /event-attendance/unlinked` - Get unlinked attendance records for fuzzy matching
  - [x] `PATCH /event-attendance/{id}/link-customer` - Link attendance record to customer
  - [x] `PATCH /event-attendance/{id}/link-partner` - Link attendance record to partner

- [ ] **Add Event History to Customer API** (`app/api/customers.py`)
  - [ ] `GET /customers/{id}/events` - Get customer's event history
  - [ ] `GET /customers/{id}/events/stats` - Get customer's event participation statistics

- [ ] **Add Event History to Partner API** (`app/api/partners.py`)
  - [ ] `GET /partners/{id}/events` - Get partner's event history
  - [ ] `GET /partners/{id}/events/stats` - Get partner's event participation statistics

### Phase 5: Testing (Backend)
- [ ] **Unit Tests**
  - [ ] Test Event model CRUD operations
  - [ ] Test EventAttendance model CRUD operations
  - [ ] Test foreign key cascade behavior (delete event -> cascade to attendance)
  - [ ] Test foreign key set null behavior (delete customer/partner -> preserve attendance)
  - [ ] Test enum validations
  - [ ] Test date validation (start_date < end_date)
  - [ ] Test array field operations (sessions_attended)

 - [ ] **Integration Tests**
  - [x] Test all event API endpoints
  - [x] Test all event attendance API endpoints
  - [ ] Test customer event history endpoints
  - [ ] Test partner event history endpoints
  - [ ] Test query performance with indexes
  - [ ] Test pagination and filtering
  - [ ] Test edge cases (unlinked companies, null foreign keys)

- [x] **Smoke Tests in Development**
  - [x] Create test event via API
  - [x] Create attendance records (unlinked)
  - [x] Query event attendance summary
  - [x] Verify soft deletes work correctly

### Phase 6: Documentation
- [x] **Update Schema Documentation** (`SCHEMA_DOCUMENTATION.md`)
  - [x] Add events table documentation
  - [x] Add event_attendance table documentation
  - [x] Document enum types
  - [x] Document relationships and foreign keys
  - [x] Add example queries

- [x] **Update API Documentation**
  - [x] Verify FastAPI auto-generated docs include new endpoints
  - [x] Add docstrings to all API endpoints
  - [x] Add usage examples for fuzzy matching workflow
  - [x] Document pagination and filtering options

- [ ] **Create Migration Notes**
  - [ ] Document migration steps for staging environment
  - [ ] Document migration steps for production environment
  - [ ] Document rollback procedure if needed

### Phase 7: Deployment
- [x] **Development Environment**
  - [x] Run migrations: `docker exec -it nvidia-partner-app alembic upgrade head`
  - [x] Verify tables exist in database
  - [x] Test API endpoints manually
  - [x] Verify data is persisted correctly

- [ ] **Staging Environment** (if applicable)
  - [ ] Coordinate with DevOps for deployment window
  - [ ] Backup database before migration
  - [ ] Run migrations
  - [ ] Run smoke tests
  - [ ] Verify API endpoints work

- [ ] **Production Environment**
  - [ ] Schedule maintenance window with stakeholders
  - [ ] Coordinate with DBA team
  - [ ] Backup production database
  - [ ] Run migrations during maintenance window
  - [ ] Run smoke tests
  - [ ] Monitor performance and logs
  - [ ] Notify Admin Portal team of completion

### Phase 8: Post-Deployment
- [ ] **Monitoring & Verification**
  - [ ] Monitor API response times for new endpoints
  - [ ] Monitor database query performance
  - [ ] Check for any errors in application logs
  - [ ] Verify indexes are being used (EXPLAIN ANALYZE queries)

- [ ] **Team Notifications**
  - [ ] Notify Admin Portal team (requester) that backend is ready
  - [ ] Share API documentation and endpoint details
  - [ ] Provide example API calls for frontend integration
  - [ ] Schedule knowledge transfer session if needed

- [ ] **Follow-up Items**
  - [ ] Gather feedback from Admin Portal team after frontend integration
  - [ ] Monitor usage patterns and optimize queries if needed
  - [ ] Consider future enhancements (sessions table normalization, partitioning, etc.)

---

*Document Version: 1.0*  
*Last Updated: October 9, 2025*

