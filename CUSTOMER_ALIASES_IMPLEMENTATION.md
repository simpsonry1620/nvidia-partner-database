# Customer Aliases System Implementation Guide

**Date**: October 16, 2025  
**Status**: READY FOR DEPLOYMENT  
**Request ID**: DB-007

## Overview

This document provides comprehensive documentation for the customer aliases system implementation, which separates name variations from organizational hierarchy in the NVIDIA Partner Database.

## Problem Solved

Previously, the `parent_customer_id` field was being used for two conflicting purposes:
1. **Organizational Hierarchy**: True organizational relationships (e.g., "US Air Force" → "Department of Defense")
2. **Name Variations**: Different spellings/abbreviations of the same entity (e.g., "DoD", "DOD", "Dept of Defense")

This dual use made it impossible to distinguish between organizational structure and name variations, blocking accurate hierarchy classification and causing data quality issues.

## Solution Implemented

A dedicated alias system with:
- **`customer_aliases` table**: Stores alternative names and variations
- **`canonical_name` field**: Official/verified name on customers table
- **Preserved hierarchy fields**: `parent_customer_id` and related fields remain for organizational structure only

## Architecture

### Database Schema

#### New Table: `customer_aliases`

```sql
CREATE TABLE customer_aliases (
    id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(id) ON DELETE CASCADE,
    alias_name VARCHAR(255) NOT NULL,
    alias_type VARCHAR(50),
    is_primary BOOLEAN DEFAULT false,
    created_by VARCHAR(100),
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true,
    CONSTRAINT unique_alias_per_customer UNIQUE(customer_id, alias_name)
);
```

**Indexes Created**:
- `ix_customer_aliases_customer_id` - Fast customer lookups
- `ix_customer_aliases_alias_name` - Direct alias searches
- `ix_customer_aliases_alias_name_lower` - Case-insensitive searches
- `ix_customer_aliases_alias_type` - Filter by alias type
- `ix_customer_aliases_is_primary` - Primary alias queries

#### Updated Table: `customers`

```sql
ALTER TABLE customers ADD COLUMN canonical_name VARCHAR(255);
```

**New Indexes**:
- `ix_customers_canonical_name` - Direct canonical name searches
- `ix_customers_canonical_name_lower` - Case-insensitive canonical name searches

### ORM Models

#### CustomerAlias Model
**Location**: `app/models/customer_alias.py`

```python
class CustomerAlias(Base):
    __tablename__ = "customer_aliases"
    
    id = Column(Integer, primary_key=True)
    customer_id = Column(Integer, ForeignKey('customers.id', ondelete='CASCADE'), nullable=False)
    alias_name = Column(String(255), nullable=False)
    alias_type = Column(String(50), nullable=True)
    is_primary = Column(Boolean, default=False)
    created_by = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
```

#### Customer Model Updates
**Location**: `app/models/customer.py`

- Added `canonical_name = Column(String(255), nullable=True, index=True)`
- Added relationship: `customer_aliases = relationship('CustomerAlias', backref='customer')`

### Pydantic Schemas

**Location**: `app/api/schemas.py`

```python
class CustomerAliasBase(BaseModel):
    alias_name: str
    alias_type: Optional[str]
    is_primary: bool = False
    created_by: Optional[str]
    notes: Optional[str]

class CustomerAliasCreate(CustomerAliasBase):
    pass

class CustomerAliasUpdate(BaseModel):
    alias_name: Optional[str]
    alias_type: Optional[str]
    is_primary: Optional[bool]
    created_by: Optional[str]
    notes: Optional[str]

class CustomerAlias(CustomerAliasBase):
    id: int
    customer_id: int
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
```

Also updated `CustomerSchema` to include `canonical_name` field.

### API Endpoints

**Location**: `app/api/customer_aliases.py`

#### Alias Management Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/customer-aliases/` | List all aliases (paginated) |
| GET | `/api/v1/customer-aliases/{alias_id}` | Get specific alias |
| POST | `/api/v1/customer-aliases/` | Create new alias |
| PUT | `/api/v1/customer-aliases/{alias_id}` | Update alias |
| DELETE | `/api/v1/customer-aliases/{alias_id}` | Soft delete alias |

#### Search Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/customer-aliases/search/by-name?q=...` | Search aliases by name |
| GET | `/api/v1/customer-aliases/customer/{customer_id}` | List customer's aliases |
| POST | `/api/v1/customer-aliases/customer/{customer_id}` | Add alias to customer |

#### Enhanced Customer Search

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/customers/search/by-name?q=...&include_aliases=true` | Search customers including aliases |

## Deployment Instructions

### Step 1: Apply Database Migration

```bash
# Run migration
docker compose exec app alembic upgrade head

# Verify migration
docker compose exec postgres psql -U postgres -d nvidia_partner_db -c "\pset pager 0" -c "\d customer_aliases"
```

### Step 2: Restart Application

```bash
# Restart FastAPI app to load new models
docker compose restart app

# Verify app is running
docker compose logs app
```

### Step 3: Verify Installation

```bash
# Test API endpoint availability
curl -X GET "http://localhost:8000/api/v1/customer-aliases/" \
  -H "Content-Type: application/json"

# Test customer search with aliases
curl -X GET "http://localhost:8000/api/v1/customers/search/by-name?q=test&include_aliases=true" \
  -H "Content-Type: application/json"
```

## Testing Guide

### Unit Tests

Run the comprehensive test suite:

```bash
# Install test dependencies if needed
pip install pytest pytest-cov

# Run all tests
pytest test_customer_aliases.py -v

# Run with coverage
pytest test_customer_aliases.py --cov=app --cov-report=html
```

**Test Coverage**:
- ✅ Alias creation with valid data
- ✅ Duplicate alias prevention (unique constraint)
- ✅ Primary alias management
- ✅ Case-insensitive search
- ✅ Cascade deletion when customer is deleted
- ✅ Soft delete functionality
- ✅ Canonical name field
- ✅ Metadata fields (created_by, notes)

### Manual Database Tests

#### Test 1: Verify Table Structure

```bash
docker compose exec postgres psql -U postgres -d nvidia_partner_db -c "\pset pager 0" -c "
SELECT column_name, data_type, is_nullable 
FROM information_schema.columns 
WHERE table_name = 'customer_aliases' 
ORDER BY ordinal_position;
"
```

**Expected Output**:
- id (integer, NO)
- customer_id (integer, NO)
- alias_name (character varying, NO)
- alias_type (character varying, YES)
- is_primary (boolean, NO)
- created_by (character varying, YES)
- notes (text, YES)
- created_at (timestamp, NO)
- updated_at (timestamp, NO)
- is_active (boolean, NO)

#### Test 2: Verify Indexes

```bash
docker compose exec postgres psql -U postgres -d nvidia_partner_db -c "\pset pager 0" -c "
SELECT indexname, tablename 
FROM pg_indexes 
WHERE tablename = 'customer_aliases' 
ORDER BY indexname;
"
```

**Expected Indexes**:
- `ix_customer_aliases_alias_name`
- `ix_customer_aliases_alias_name_lower`
- `ix_customer_aliases_alias_type`
- `ix_customer_aliases_customer_id`
- `ix_customer_aliases_is_primary`
- `customer_aliases_pkey`
- `unique_alias_per_customer`

#### Test 3: Test Unique Constraint

```bash
# Connect to database
docker compose exec postgres psql -U postgres -d nvidia_partner_db << EOF
\pset pager 0

-- Create test customer
INSERT INTO customers (name) VALUES ('Test Customer') RETURNING id;

-- Note the returned ID (let's say it's 9999)
-- Create first alias
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'TestAlias');

-- Try to create duplicate - should fail
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'TestAlias');

-- Cleanup
DELETE FROM customers WHERE id = 9999;
EOF
```

**Expected Result**: Second INSERT should fail with unique constraint violation.

#### Test 4: Test Cascade Deletion

```bash
docker compose exec postgres psql -U postgres -d nvidia_partner_db << EOF
\pset pager 0

-- Create test customer
INSERT INTO customers (name) VALUES ('Delete Test') RETURNING id;

-- Note the returned ID (let's say it's 9999)
-- Create aliases
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'Alias1');
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'Alias2');

-- Verify aliases exist
SELECT COUNT(*) FROM customer_aliases WHERE customer_id = 9999;

-- Delete customer
DELETE FROM customers WHERE id = 9999;

-- Verify aliases are deleted
SELECT COUNT(*) FROM customer_aliases WHERE customer_id = 9999;

EOF
```

**Expected Result**: 
- First query returns 2
- Second query returns 0 (cascade delete worked)

#### Test 5: Test Case-Insensitive Search

```bash
docker compose exec postgres psql -U postgres -d nvidia_partner_db << EOF
\pset pager 0

-- Create test customer and aliases
INSERT INTO customers (name) VALUES ('Test Company') RETURNING id;

-- Note the returned ID (let's say it's 9999)
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'DoD');
INSERT INTO customer_aliases (customer_id, alias_name) VALUES (9999, 'DEPARTMENT OF DEFENSE');

-- Test case-insensitive search
SELECT * FROM customer_aliases 
WHERE customer_id = 9999 
  AND LOWER(alias_name) LIKE LOWER('%dod%');

-- Cleanup
DELETE FROM customers WHERE id = 9999;
EOF
```

**Expected Result**: Both aliases should be returned despite different cases.

#### Test 6: Test Primary Alias

```bash
docker compose exec postgres psql -U postgres -d nvidia_partner_db << EOF
\pset pager 0

-- Create test customer
INSERT INTO customers (name) VALUES ('Alias Test') RETURNING id;

-- Note the returned ID (let's say it's 9999)
-- Create aliases with one marked as primary
INSERT INTO customer_aliases (customer_id, alias_name, is_primary) 
VALUES (9999, 'PrimaryAlias', true);

INSERT INTO customer_aliases (customer_id, alias_name, is_primary) 
VALUES (9999, 'SecondaryAlias', false);

-- Verify only one is primary
SELECT alias_name, is_primary 
FROM customer_aliases 
WHERE customer_id = 9999 
ORDER BY alias_name;

-- Cleanup
DELETE FROM customers WHERE id = 9999;
EOF
```

**Expected Result**: One alias with is_primary=true, one with is_primary=false.

### API Integration Tests

#### Test Alias Creation via API

```bash
# Create a customer first
curl -X POST "http://localhost:8000/api/v1/customers" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Company",
    "canonical_name": "Test Company Inc"
  }' | jq '.id'

# Note the customer ID (e.g., 123)
# Create an alias
curl -X POST "http://localhost:8000/api/v1/customer-aliases/" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": 123,
    "alias_name": "TC",
    "alias_type": "abbreviation",
    "is_primary": true,
    "created_by": "test@example.com",
    "notes": "Common abbreviation"
  }' | jq '.'
```

**Expected Result**: 201 Created with alias details.

#### Test Alias Search via API

```bash
# Search for customer including aliases
curl -X GET "http://localhost:8000/api/v1/customers/search/by-name?q=TC&include_aliases=true" \
  -H "Content-Type: application/json" | jq '.'
```

**Expected Result**: Returns customers whose name, canonical_name, or aliases match "TC".

#### Test List Customer Aliases

```bash
# List all aliases for customer 123
curl -X GET "http://localhost:8000/api/v1/customer-aliases/customer/123" \
  -H "Content-Type: application/json" | jq '.'
```

**Expected Result**: Returns list of aliases for that customer.

## Performance Considerations

### Query Performance

The implementation uses strategic indexes for optimal performance:

1. **Alias Lookup by Customer**: `ix_customer_aliases_customer_id`
2. **Search by Name**: `ix_customer_aliases_alias_name` + case-insensitive `ix_customer_aliases_alias_name_lower`
3. **Type Filtering**: `ix_customer_aliases_alias_type`
4. **Primary Alias**: `ix_customer_aliases_is_primary`

### Expected Performance Metrics

For ~10,000 customers with ~5-10 aliases per major customer:

| Query Type | Expected Time | Index Used |
|-----------|---------------|-----------|
| Get all aliases for customer | <1ms | customer_id index |
| Search by alias name (exact) | <1ms | alias_name index |
| Search by alias name (partial, case-insensitive) | 2-5ms | alias_name_lower index |
| Get primary alias for customer | <1ms | customer_id + is_primary |

## Data Migration

### Identifying Name Variations

After deployment, use this query to identify customers currently using `parent_customer_id` for name variations:

```sql
SELECT 
  c1.id as child_id,
  c1.name as child_name,
  c2.id as parent_id,
  c2.name as parent_name,
  similarity(c1.name, c2.name) as name_similarity
FROM customers c1
JOIN customers c2 ON c1.parent_customer_id = c2.id
WHERE 
  c1.hierarchy_level <= 1
  AND (
    -- Names are very similar (potential variations)
    similarity(c1.name, c2.name) > 0.6
    -- Or one is an abbreviation of the other
    OR LENGTH(c1.name) < LENGTH(c2.name) * 0.5
  )
ORDER BY name_similarity DESC, c2.name, c1.name;
```

### Manual Review and Conversion

1. Review results from the similarity query
2. For each name variation identified:
   - If it's truly a hierarchy relationship, keep `parent_customer_id`
   - If it's a name variation, add an alias instead
3. Use API endpoints to add aliases:

```bash
# Add alias for identified name variation
curl -X POST "http://localhost:8000/api/v1/customer-aliases/" \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": <PARENT_ID>,
    "alias_name": "<VARIATION_NAME>",
    "alias_type": "alternate_spelling",
    "created_by": "admin@example.com",
    "notes": "Migrated from parent_customer_id relationship"
  }'

# Then remove the parent_customer_id relationship
curl -X PUT "http://localhost:8000/api/v1/customers/<CHILD_ID>" \
  -H "Content-Type: application/json" \
  -d '{
    "parent_customer_id": null
  }'
```

## Rollback Procedures

If issues are discovered after deployment:

### Full Rollback

```bash
# Downgrade database
docker compose exec app alembic downgrade -1

# Verify rollback
docker compose exec postgres psql -U postgres -d nvidia_partner_db -c "\pset pager 0" -c "\d customer_aliases"

# Should return: "Did not find any relation named customer_aliases"

# Restart application
docker compose restart app
```

### Selective Rollback (Keep Some Data)

```sql
-- If you need to keep data but remove the feature:

-- Backup aliases (optional)
CREATE TABLE customer_aliases_backup AS SELECT * FROM customer_aliases;

-- Remove the table
DROP TABLE customer_aliases CASCADE;

-- Remove canonical_name column
ALTER TABLE customers DROP COLUMN canonical_name;

-- Drop indexes
DROP INDEX IF EXISTS ix_customers_canonical_name;
DROP INDEX IF EXISTS ix_customers_canonical_name_lower;
```

## Monitoring and Maintenance

### Monitor Alias Usage

```sql
-- Count aliases per customer
SELECT 
  customer_id,
  COUNT(*) as alias_count,
  COUNT(CASE WHEN is_primary THEN 1 END) as primary_count
FROM customer_aliases
WHERE is_active = true
GROUP BY customer_id
ORDER BY alias_count DESC
LIMIT 20;

-- Find customers with most aliases
SELECT 
  c.id,
  c.name,
  COUNT(ca.id) as total_aliases
FROM customers c
LEFT JOIN customer_aliases ca ON c.id = ca.customer_id AND ca.is_active = true
GROUP BY c.id, c.name
HAVING COUNT(ca.id) > 0
ORDER BY COUNT(ca.id) DESC
LIMIT 20;
```

### Health Check Queries

```sql
-- Verify table integrity
SELECT 
  'customer_aliases' as table_name,
  COUNT(*) as total_rows,
  COUNT(DISTINCT customer_id) as unique_customers,
  COUNT(CASE WHEN is_active = true THEN 1 END) as active_aliases,
  COUNT(CASE WHEN is_primary = true THEN 1 END) as primary_aliases
FROM customer_aliases;

-- Check for orphaned aliases
SELECT COUNT(*) as orphaned_aliases
FROM customer_aliases ca
LEFT JOIN customers c ON ca.customer_id = c.id
WHERE c.id IS NULL;
```

## Integration Points

### Frontend Changes (Handled by Web Portal Team)

After this database implementation, the web portal team will need to:

1. Update Prisma schema with `CustomerAlias` model
2. Create API routes for alias management
3. Add UI for alias management in customer edit page
4. Update search functionality to include aliases
5. Update POS processing to check aliases before creating duplicates

### Backend API Changes (Related: API-002)

Backend API team will need to:

1. Create CRUD endpoints for customer aliases (✅ Already done)
2. Enhance customer search to include alias matching (✅ Already done)
3. Update customer response model to include canonical_name (✅ Already done)
4. Add alias information to customer detail responses

## Support and Questions

For questions about this implementation:

1. Review this documentation
2. Check test files: `test_customer_aliases.py`
3. Review API endpoint code: `app/api/customer_aliases.py`
4. Check ORM models: `app/models/customer_alias.py`, `app/models/customer.py`

## Changelog

### Version 1.0 (October 16, 2025)

**Initial Implementation**:
- ✅ Created `customer_aliases` table with all required fields
- ✅ Added `canonical_name` field to customers table
- ✅ Created ORM models for CustomerAlias
- ✅ Implemented Pydantic schemas for API
- ✅ Created CRUD API endpoints
- ✅ Integrated alias search into customer search
- ✅ Comprehensive test suite
- ✅ Database migration with upgrade/downgrade
- ✅ Performance-optimized indexes
- ✅ Cascade deletion support
- ✅ Soft delete via is_active flag

**Features**:
- Multiple aliases per customer
- Case-insensitive search
- Primary alias management
- Metadata tracking (created_by, notes)
- Alias type classification
- Unique constraint per customer
- Full backward compatibility
