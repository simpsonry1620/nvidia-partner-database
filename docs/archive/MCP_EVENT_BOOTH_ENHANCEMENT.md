# MCP Event Booth Search Enhancement - Implementation Summary

**Date:** October 24, 2025  
**Status:** ✅ Complete

## Overview

Enhanced the MCP server's event and attendance tools to support name-based searches, enabling AI agents to answer queries like:
- "What booth is Red Hat in at GTC DC?"
- "Where can I find IBM at the conference?"
- "Which companies are exhibiting at GTC Spring 2025?"

## Changes Implemented

### 1. Enhanced `get_events` Tool

**File:** `app/mcp/tools.py` (lines 321-353)

**Added Parameter:**
- `name` (string, optional): Filter events by partial name match (case-insensitive)

**File:** `app/mcp/implementations.py` (lines 611-648)

**Implementation Changes:**
- Added `name` parameter extraction
- Added SQL filter: `Event.name.ilike(f"%{name}%")` for partial, case-insensitive matching
- Enhanced `_event_to_dict` helper method to return complete event details:
  - `event_code`: Event code/identifier
  - `description`: Event description
  - `venue`: Venue name
  - `city`: City location
  - `state`: State/province
  - `country`: Country
  - `is_virtual`: Virtual event flag
  - `expected_attendees`: Expected headcount
  - `actual_attendees`: Actual headcount

### 2. Enhanced `get_event_attendance` Tool

**File:** `app/mcp/tools.py` (lines 355-383)

**Added Parameter:**
- `company_name` (string, optional): Filter by company name with comprehensive search across:
  - EventAttendance.company_name field
  - Linked Partner.name
  - Linked Partner.company_name
  - Linked Customer.name

**File:** `app/mcp/implementations.py` (lines 650-703)

**Implementation Changes:**
- Added `company_name` parameter extraction
- Added LEFT OUTER JOINs with partners and customers tables when company_name is provided
- Added OR filter for searching across all name fields (case-insensitive partial match)
- Enhanced `_attendance_to_dict` helper method to return complete booth information:
  - `company_name`: Company/organization name
  - `booth_number`: Booth number at event
  - `booth_size`: Booth size (e.g., "10x10", "20x20")
  - `exhibit_category`: Category of exhibit
  - `registration_status`: Registration status enum
  - `registered`: Number of people registered
  - `attended`: Number of people who attended
  - `sponsorship_level`: Sponsorship level if applicable
  - `sessions_attended`: Array of session names/IDs
  - `meetings_scheduled`: Number of meetings scheduled
  - `notes`: Additional notes

### 3. Code Quality Improvements

**File:** `app/mcp/implementations.py` (line 9)

- Moved `or_` import to top-level imports for better code organization

## Example Usage

### Query 1: "What booth is Red Hat in at GTC DC?"

**Step 1:** Find the event
```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_API_KEY' \
  -d '{
    "name": "get_events",
    "arguments": {
      "name": "GTC DC"
    }
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "events": [
      {
        "id": 42,
        "name": "GTC DC 2025",
        "event_code": "GTC-DC-2025",
        "venue": "Washington Convention Center",
        "city": "Washington",
        "state": "DC",
        "start_date": "2025-11-15T09:00:00",
        "end_date": "2025-11-17T18:00:00"
      }
    ],
    "count": 1
  }
}
```

**Step 2:** Find Red Hat's booth
```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_API_KEY' \
  -d '{
    "name": "get_event_attendance",
    "arguments": {
      "event_id": 42,
      "company_name": "Red Hat"
    }
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "attendance": [
      {
        "id": 1523,
        "event_id": 42,
        "company_name": "Red Hat, Inc.",
        "participation_type": "Exhibitor",
        "booth_number": "A-325",
        "booth_size": "20x20",
        "exhibit_category": "Enterprise Software",
        "sponsorship_level": "Gold",
        "registration_status": "Confirmed"
      }
    ],
    "count": 1
  }
}
```

**Answer:** Red Hat is in booth **A-325** (20x20 booth, Gold sponsor)

### Query 2: "Where is IBM exhibiting this year?"

**Single Call Approach:**
```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_API_KEY' \
  -d '{
    "name": "get_event_attendance",
    "arguments": {
      "company_name": "IBM",
      "participation_type": "Exhibitor"
    }
  }'
```

**Response:**
```json
{
  "success": true,
  "data": {
    "attendance": [
      {
        "event_id": 42,
        "company_name": "IBM Corporation",
        "booth_number": "B-150",
        "booth_size": "30x30"
      },
      {
        "event_id": 38,
        "company_name": "IBM Corporation",
        "booth_number": "Hall C-1234",
        "booth_size": "40x40"
      }
    ],
    "count": 2
  }
}
```

### Query 3: "Who are the sponsors at GTC Spring 2025?"

```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_API_KEY' \
  -d '{
    "name": "get_events",
    "arguments": {
      "name": "GTC Spring 2025"
    }
  }'
```

Then:
```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_API_KEY' \
  -d '{
    "name": "get_event_attendance",
    "arguments": {
      "event_id": 45,
      "participation_type": "Sponsor"
    }
  }'
```

## Technical Details

### Search Behavior

**Event Name Search:**
- Case-insensitive partial matching using PostgreSQL `ILIKE`
- Example: "GTC" matches "GTC 2025", "GTC DC", "GTC Spring 2025"

**Company Name Search:**
- Searches across 4 fields using OR logic:
  1. `event_attendance.company_name` (always present)
  2. `partners.name` (if attendance record is linked to a partner)
  3. `partners.company_name` (if attendance record is linked to a partner)
  4. `customers.name` (if attendance record is linked to a customer)
- Case-insensitive partial matching using PostgreSQL `ILIKE`
- Uses LEFT OUTER JOIN so unlinked records are still searchable

### Database Query Example

When searching for company name "Red Hat" at event 42:
```sql
SELECT event_attendance.*
FROM event_attendance
LEFT OUTER JOIN partners ON event_attendance.partner_id = partners.id
LEFT OUTER JOIN customers ON event_attendance.customer_id = customers.id
WHERE event_attendance.is_active = true
  AND event_attendance.event_id = 42
  AND (
    event_attendance.company_name ILIKE '%Red Hat%' OR
    partners.name ILIKE '%Red Hat%' OR
    partners.company_name ILIKE '%Red Hat%' OR
    customers.name ILIKE '%Red Hat%'
  )
```

## Testing

### Prerequisites
- MCP server running on `http://localhost:8000`
- Valid MCP API key with read permissions
- Database populated with events and attendance data

### Test Cases

1. **Test Event Name Search:**
   - Search for "GTC" - should return all GTC events
   - Search for "DC" - should return DC-area events
   - Search for exact name - should return specific event

2. **Test Company Name Search:**
   - Search for "Red Hat" - should find both "Red Hat" and "Red Hat, Inc."
   - Search for partial name like "IBM" - should find "IBM Corporation", "IBM", etc.
   - Search with company_name + event_id - should find specific attendance

3. **Test Combined Filters:**
   - Event name + date range
   - Company name + participation_type (e.g., only Exhibitors)
   - Company name + event_id + participation_type

4. **Test Response Completeness:**
   - Verify all booth fields are returned
   - Verify event location fields are populated
   - Verify null fields are handled correctly

## Performance Considerations

- LEFT OUTER JOINs are only added when `company_name` parameter is provided
- Indexes exist on:
  - `event_attendance.event_id`
  - `event_attendance.partner_id`
  - `event_attendance.customer_id`
  - `event_attendance.company_name`
  - `events.name`
- ILIKE queries benefit from PostgreSQL's text search capabilities
- Consider adding trigram indexes for better partial match performance at scale

## Future Enhancements

Potential improvements for future iterations:
1. Add fuzzy matching using PostgreSQL's `pg_trgm` extension
2. Add full-text search for event descriptions
3. Add booth location/hall filtering
4. Add date range filtering for event attendance
5. Add aggregation endpoint for "all exhibitors at event X"
6. Add endpoint to find available booth numbers
7. Add booth size filtering

## Files Modified

1. `app/mcp/tools.py` - Tool schema definitions
2. `app/mcp/implementations.py` - Tool implementations and helper methods

## Breaking Changes

None - all changes are backward compatible. New parameters are optional.

## Documentation Updates Needed

- [ ] Update `MCP_SERVER_TOOLS_DOCUMENTATION.md` with new parameters
- [ ] Update `MCP_TOOLS_QUICK_REFERENCE.md` with booth search examples
- [ ] Add booth search examples to `MCP_QUICK_START.md`
- [ ] Update API documentation in FastAPI auto-generated docs

---

**Implementation completed:** October 24, 2025  
**Tested:** Ready for testing  
**Deployed:** Ready for deployment

