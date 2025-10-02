# GenAI Scorecard API Guide

## Overview

The GenAI Scorecard API provides comprehensive endpoints for creating, managing, and analyzing partner assessments for Generative AI and Agentic AI initiatives. All endpoints are available at `/api/v1/genai-scorecards`.

## Base URL

```
http://localhost:8000/api/v1/genai-scorecards
```

## API Endpoints

### 1. Create Scorecard

**POST** `/`

Create a new GenAI Scorecard for a partner.

**Request Body:**
```json
{
  "partner_id": 1,
  "assessed_by": "Jane Doe",
  "assessment_date": "2025-10-01T12:00:00",
  "assessment_notes": "Q4 2025 assessment for federal AI initiative",
  
  "use_case_type": "Needle Moving Use Case(s)",
  "use_case_score": 10,
  "use_case_notes": "Developing mission-critical AI for DoD",
  
  "journey_readiness": "Team of Agents",
  "journey_readiness_score": 10,
  
  "data_scientist_count": "100+",
  "data_scientist_score": 10,
  
  "nvidia_certifications": "2+ certifications / programs",
  "nvidia_certifications_score": 10,
  
  "nvaie_adoption": "10+ NVAIE Licenses / Multiple CUDA + SDK",
  "nvaie_adoption_score": 10,
  
  "cuda_sdk_impact": "Must Have / Strong Impact",
  "cuda_sdk_impact_score": 10,
  
  "gpu_demand": "Intensive",
  "gpu_demand_score": 10,
  
  "gpu_type": "Blackwell GPUs",
  "gpu_type_score": 10,
  
  "deployment_scale": "Large Deployed Base",
  "deployment_scale_score": 10,
  
  "govt_programs": "1+ Prime / 2+ Sub",
  "govt_programs_score": 10,
  
  "fedramp_certification": "FEDRAMP + IL 5, 6, or 7",
  "fedramp_certification_score": 10,
  
  "willingness_to_share": "Complete willingness / trust",
  "willingness_to_share_score": 10,
  
  "contract_value": "$100M+",
  "contract_value_score": 10,
  
  "startup_funding": "$100M+",
  "startup_funding_score": 10,
  
  "annual_revenue_level": "$5M+",
  "annual_revenue_score": 10
}
```

**Response:** Complete scorecard with calculated `total_score`

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/genai-scorecards \
  -H "Content-Type: application/json" \
  -d @scorecard.json
```

---

### 2. Get All Scorecards

**GET** `/`

Get all scorecards with optional filtering and pagination.

**Query Parameters:**
- `skip` (int, default: 0): Number of records to skip
- `limit` (int, default: 100, max: 1000): Maximum records to return
- `partner_id` (int, optional): Filter by partner ID
- `min_score` (int, optional): Minimum total score (0-150)
- `max_score` (int, optional): Maximum total score (0-150)
- `assessed_by` (str, optional): Filter by assessor name (partial match)
- `order_by` (str, default: "assessment_date"): Field to sort by (assessment_date, total_score, created_at)
- `order_desc` (bool, default: true): Sort descending

**Example:**
```bash
# Get top 20 scorecards with score > 100
curl "http://localhost:8000/api/v1/genai-scorecards?min_score=100&limit=20&order_by=total_score"

# Get scorecards for a specific partner
curl "http://localhost:8000/api/v1/genai-scorecards?partner_id=1"

# Get scorecards assessed by specific person
curl "http://localhost:8000/api/v1/genai-scorecards?assessed_by=Jane"
```

---

### 3. Get Top Scorecards

**GET** `/top`

Get the top-scoring partners (latest scorecard for each partner).

**Query Parameters:**
- `limit` (int, default: 10, max: 100): Number of top partners to return

**Example:**
```bash
# Get top 10 partners
curl "http://localhost:8000/api/v1/genai-scorecards/top"

# Get top 25 partners
curl "http://localhost:8000/api/v1/genai-scorecards/top?limit=25"
```

**Response:**
```json
[
  {
    "id": 123,
    "partner_id": 1,
    "assessment_date": "2025-10-01T12:00:00",
    "assessed_by": "Jane Doe",
    "total_score": 145,
    "created_at": "2025-10-01T12:00:00",
    "is_active": true
  }
]
```

---

### 4. Get Partner Scorecards

**GET** `/partner/{partner_id}`

Get all scorecards for a specific partner (progress tracking).

**Path Parameters:**
- `partner_id` (int): Partner ID

**Query Parameters:**
- `include_inactive` (bool, default: false): Include archived scorecards

**Example:**
```bash
# Get all active scorecards for partner 1
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1"

# Include inactive scorecards
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1?include_inactive=true"
```

---

### 5. Get Latest Partner Scorecard

**GET** `/partner/{partner_id}/latest`

Get the most recent scorecard for a partner.

**Example:**
```bash
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1/latest"
```

**Response:** Complete scorecard with all fields

---

### 6. Get Scorecard by ID

**GET** `/{scorecard_id}`

Get a specific scorecard by its ID.

**Example:**
```bash
curl "http://localhost:8000/api/v1/genai-scorecards/123"
```

---

### 7. Update Scorecard (Partial)

**PATCH** `/{scorecard_id}`

Update specific fields of a scorecard (partial update).

**Request Body (only include fields to update):**
```json
{
  "use_case_score": 10,
  "use_case_notes": "Updated assessment after review",
  "gpu_demand": "Intensive",
  "gpu_demand_score": 10
}
```

**Example:**
```bash
curl -X PATCH http://localhost:8000/api/v1/genai-scorecards/123 \
  -H "Content-Type: application/json" \
  -d '{"use_case_score": 10, "use_case_notes": "Updated"}'
```

---

### 8. Replace Scorecard (Full Update)

**PUT** `/{scorecard_id}`

Replace entire scorecard with new values.

**Request Body:** Same as Create (but partner_id is ignored)

**Example:**
```bash
curl -X PUT http://localhost:8000/api/v1/genai-scorecards/123 \
  -H "Content-Type: application/json" \
  -d @updated_scorecard.json
```

---

### 9. Delete Scorecard

**DELETE** `/{scorecard_id}`

Soft delete a scorecard (sets is_active to False).

**Example:**
```bash
curl -X DELETE http://localhost:8000/api/v1/genai-scorecards/123
```

**Response:**
```json
{
  "message": "Scorecard deleted successfully",
  "scorecard_id": 123
}
```

---

### 10. Restore Scorecard

**POST** `/{scorecard_id}/restore`

Restore a soft-deleted scorecard.

**Example:**
```bash
curl -X POST http://localhost:8000/api/v1/genai-scorecards/123/restore
```

---

### 11. Get Statistics

**GET** `/statistics/overview`

Get overall scorecard statistics and insights.

**Example:**
```bash
curl "http://localhost:8000/api/v1/genai-scorecards/statistics/overview"
```

**Response:**
```json
{
  "total_scorecards": 150,
  "total_partners_assessed": 75,
  "average_score": 82.5,
  "min_score": 25,
  "max_score": 148,
  "score_distribution": {
    "0-30 (Low)": 5,
    "30-60 (Below Average)": 20,
    "60-90 (Average)": 45,
    "90-120 (Above Average)": 60,
    "120-150 (Excellent)": 20
  }
}
```

---

### 12. Get Partner Progress

**GET** `/partner/{partner_id}/progress`

Get detailed progress tracking for a partner over time.

**Example:**
```bash
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1/progress"
```

**Response:**
```json
{
  "partner_id": 1,
  "partner_name": "Example Corp",
  "total_assessments": 4,
  "first_assessment": "2024-01-01T12:00:00",
  "latest_assessment": "2025-10-01T12:00:00",
  "first_score": 65,
  "latest_score": 125,
  "score_change": 60,
  "score_change_percent": 92.31,
  "average_score": 89.25,
  "timeline": [
    {
      "date": "2024-01-01T12:00:00",
      "score": 65,
      "assessed_by": "John Smith"
    },
    {
      "date": "2024-04-01T12:00:00",
      "score": 75,
      "assessed_by": "Jane Doe"
    },
    {
      "date": "2024-07-01T12:00:00",
      "score": 105,
      "assessed_by": "Jane Doe"
    },
    {
      "date": "2025-10-01T12:00:00",
      "score": 125,
      "assessed_by": "Jane Doe"
    }
  ]
}
```

---

## Enum Values Reference

### Use Case Types
- `"Common Use Case"` → Score: 1
- `"Differentiated Use Case"` → Score: 5
- `"Needle Moving Use Case(s)"` → Score: 10

### GenAI Journey Readiness
- `"LLM / ChatBot"` → Score: 1
- `"Reasoning / 1 Agent"` → Score: 5
- `"Team of Agents"` → Score: 10

### Data Scientist Count
- `"1-10"` → Score: 1
- `"10-100"` → Score: 5
- `"100+"` → Score: 10

### NVIDIA Certifications
- `"No certifications / programs"` → Score: 1
- `"1 certification / program"` → Score: 5
- `"2+ certifications / programs"` → Score: 10

### NVAIE Adoption Readiness
- `"Aware but just Testing"` → Score: 1
- `"1-10 NVAIE Licenses / 1 CUDA + SDK"` → Score: 5
- `"10+ NVAIE Licenses / Multiple CUDA + SDK"` → Score: 10

### CUDA/SDK Impact
- `"None / Minimal Impact"` → Score: 1
- `"Good to Have / Moderate Impact"` → Score: 5
- `"Must Have / Strong Impact"` → Score: 10

### GPU Demand
- `"Unknown"` → Score: 1
- `"Moderate"` → Score: 5
- `"Intensive"` → Score: 10

### GPU Type
- `"None / Gaming GPUs"` → Score: 1
- `"Hopper GPUs or Older"` → Score: 5
- `"Blackwell GPUs"` → Score: 10

### Deployment Scale
- `"Beta or POC"` → Score: 1
- `"Small Deployment"` → Score: 5
- `"Large Deployed Base"` → Score: 10

### Government Programs
- `"None"` → Score: 1
- `"No prime / 1+ Sub"` → Score: 5
- `"1+ Prime / 2+ Sub"` → Score: 10

### FEDRAMP Certification
- `"Not yet"` → Score: 1
- `"FEDRAMP Only"` → Score: 5
- `"FEDRAMP + IL 5, 6, or 7"` → Score: 10

### Willingness to Share
- `"Not willing"` → Score: 1
- `"Minimal willingness / trust"` → Score: 5
- `"Complete willingness / trust"` → Score: 10

### Contract Value
- `"$0 - $10M"` → Score: 1
- `"$10M - $100M"` → Score: 5
- `"$100M+"` → Score: 10

### Startup Funding
- `"$0 - $50M"` → Score: 1
- `"$50 - $100M"` → Score: 5
- `"$100M+"` → Score: 10

### Annual Revenue
- `"$0 - $1M"` → Score: 1
- `"$1 - $5M"` → Score: 5
- `"$5M+"` → Score: 10

---

## Common Use Cases

### 1. Create a Comprehensive Scorecard

```bash
curl -X POST http://localhost:8000/api/v1/genai-scorecards \
  -H "Content-Type: application/json" \
  -d '{
    "partner_id": 1,
    "assessed_by": "Jane Doe",
    "assessment_notes": "Q4 2025 federal assessment",
    "use_case_type": "Needle Moving Use Case(s)",
    "use_case_score": 10,
    "journey_readiness": "Team of Agents",
    "journey_readiness_score": 10,
    "data_scientist_count": "100+",
    "data_scientist_score": 10,
    "nvidia_certifications": "2+ certifications / programs",
    "nvidia_certifications_score": 10,
    "gpu_demand": "Intensive",
    "gpu_demand_score": 10,
    "deployment_scale": "Large Deployed Base",
    "deployment_scale_score": 10
  }'
```

### 2. Find High-Priority Partners

```bash
# Get partners with scores > 120
curl "http://localhost:8000/api/v1/genai-scorecards?min_score=120&order_by=total_score&limit=20"
```

### 3. Track Partner Progress

```bash
# Get all assessments for a partner over time
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1"

# Get detailed progress metrics
curl "http://localhost:8000/api/v1/genai-scorecards/partner/1/progress"
```

### 4. Update Specific Categories

```bash
# Update just the GPU-related scores
curl -X PATCH http://localhost:8000/api/v1/genai-scorecards/123 \
  -H "Content-Type: application/json" \
  -d '{
    "gpu_type": "Blackwell GPUs",
    "gpu_type_score": 10,
    "gpu_demand": "Intensive",
    "gpu_demand_score": 10
  }'
```

### 5. Get Portfolio Overview

```bash
# Get statistics
curl "http://localhost:8000/api/v1/genai-scorecards/statistics/overview"

# Get top 10 partners
curl "http://localhost:8000/api/v1/genai-scorecards/top"
```

---

## Interactive API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These provide interactive API documentation where you can test endpoints directly from your browser.

---

## Error Responses

### 404 Not Found
```json
{
  "detail": "Partner not found"
}
```

### 400 Bad Request
```json
{
  "detail": "Invalid scorecard data"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "use_case_score"],
      "msg": "ensure this value is less than or equal to 10",
      "type": "value_error.number.not_le"
    }
  ]
}
```

---

*Last Updated: October 2, 2025*
*Version: 1.0*

