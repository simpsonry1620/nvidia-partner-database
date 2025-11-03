# Web Portal - GenAI Scorecard Integration Guide

## 🏗️ Architecture Overview

You're absolutely right to be confused! Here's the complete picture:

### Two Separate Applications

```
┌─────────────────────────────────────────────────────────────┐
│                    PostgreSQL Database                       │
│                  (nvidia_partner_db)                         │
│  Tables: partners, customers, genai_scorecards, etc.        │
└─────────────────┬───────────────────────────┬───────────────┘
                  │                           │
                  │                           │
    ┌─────────────▼──────────┐   ┌───────────▼────────────┐
    │   FastAPI Backend      │   │   Web Portal Frontend  │
    │   (this repo)          │   │   (your project)       │
    │                        │   │                        │
    │   • Python/SQLAlchemy  │   │   • Next.js/Prisma     │
    │   • Models in          │   │   • schema.prisma      │
    │     app/models/        │   │   • Direct DB access   │
    │   • API endpoints at   │   │                        │
    │     /api/v1/           │   │                        │
    └────────────────────────┘   └────────────────────────┘
```

### What Just Happened

The **GenAI Scorecard was added to the FastAPI backend** (this repo):
- ✅ Database table `genai_scorecards` created in PostgreSQL
- ✅ SQLAlchemy model in `app/models/genai_scorecard.py`
- ✅ 12 API endpoints at `/api/v1/genai-scorecards`
- ✅ Complete CRUD operations, analytics, and progress tracking

## 🎯 Your Integration Options

You have **TWO ways** to integrate the GenAI Scorecard into your web portal:

---

### ✅ Option A: Use FastAPI Endpoints (RECOMMENDED)

**Pros:**
- ✅ No schema duplication
- ✅ Business logic already implemented
- ✅ Validation, filtering, sorting built-in
- ✅ Score calculation automatic
- ✅ Progress tracking and analytics included
- ✅ Consistent with other portal features (if you're using APIs)

**Implementation:**

```typescript
// lib/api/genai-scorecards.ts
const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

export async function createScorecard(data: ScorecardCreate) {
  const response = await fetch(`${API_BASE}/genai-scorecards`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
  return response.json();
}

export async function getPartnerScorecards(partnerId: number) {
  const response = await fetch(`${API_BASE}/genai-scorecards/partner/${partnerId}`);
  return response.json();
}

export async function getTopScorecards(limit = 10) {
  const response = await fetch(`${API_BASE}/genai-scorecards/top?limit=${limit}`);
  return response.json();
}

export async function getStatistics() {
  const response = await fetch(`${API_BASE}/genai-scorecards/statistics/overview`);
  return response.json();
}
```

**Available Endpoints:**
- `POST /genai-scorecards` - Create scorecard
- `GET /genai-scorecards` - List all (with filters)
- `GET /genai-scorecards/top` - Top-scoring partners
- `GET /genai-scorecards/partner/{id}` - All scorecards for partner
- `GET /genai-scorecards/partner/{id}/latest` - Latest scorecard
- `GET /genai-scorecards/{id}` - Get by ID
- `PATCH /genai-scorecards/{id}` - Update
- `DELETE /genai-scorecards/{id}` - Delete
- `GET /genai-scorecards/statistics/overview` - Statistics
- `GET /genai-scorecards/partner/{id}/progress` - Progress tracking

**API Documentation:**
- Swagger UI: http://localhost:8000/docs
- See: `GENAI_SCORECARD_API_GUIDE.md`

---

### Option B: Add Prisma Model (Direct DB Access)

**Pros:**
- ✅ Direct database queries
- ✅ TypeScript type safety
- ✅ Integrated with your existing Prisma models

**Cons:**
- ⚠️ Must implement business logic yourself
- ⚠️ Score calculation not automatic
- ⚠️ Need to handle validation
- ⚠️ Must maintain schema in sync with backend

**Implementation:**

Add this to your `schema.prisma`:

```prisma
model GenAIScorecard {
  id                            Int       @id @default(autoincrement())
  partnerId                     Int       @map("partner_id")
  
  // Assessment metadata
  assessmentDate                DateTime  @default(now()) @map("assessment_date")
  assessedBy                    String?   @map("assessed_by") @db.VarChar(255)
  assessmentNotes               String?   @map("assessment_notes") @db.Text
  
  // Category 1: Use Case
  useCaseType                   String?   @map("use_case_type") @db.VarChar(50)
  useCaseScore                  Int?      @map("use_case_score")
  useCaseNotes                  String?   @map("use_case_notes") @db.Text
  
  // Category 2: Journey Readiness
  journeyReadiness              String?   @map("journey_readiness") @db.VarChar(50)
  journeyReadinessScore         Int?      @map("journey_readiness_score")
  journeyReadinessNotes         String?   @map("journey_readiness_notes") @db.Text
  
  // Category 3: Data Scientists
  dataScientistCount            String?   @map("data_scientist_count") @db.VarChar(20)
  dataScientistScore            Int?      @map("data_scientist_score")
  dataScientistNotes            String?   @map("data_scientist_notes") @db.Text
  
  // Category 4: NVIDIA Certifications
  nvidiaCertifications          String?   @map("nvidia_certifications") @db.VarChar(50)
  nvidiaCertificationsScore     Int?      @map("nvidia_certifications_score")
  nvidiaCertificationsNotes     String?   @map("nvidia_certifications_notes") @db.Text
  
  // Category 5: NVAIE Adoption
  nvaieAdoption                 String?   @map("nvaie_adoption") @db.VarChar(100)
  nvaieAdoptionScore            Int?      @map("nvaie_adoption_score")
  nvaieAdoptionNotes            String?   @map("nvaie_adoption_notes") @db.Text
  
  // Category 6: CUDA/SDK Impact
  cudaSdkImpact                 String?   @map("cuda_sdk_impact") @db.VarChar(50)
  cudaSdkImpactScore            Int?      @map("cuda_sdk_impact_score")
  cudaSdkImpactNotes            String?   @map("cuda_sdk_impact_notes") @db.Text
  
  // Category 7: GPU Demand
  gpuDemand                     String?   @map("gpu_demand") @db.VarChar(20)
  gpuDemandScore                Int?      @map("gpu_demand_score")
  gpuDemandNotes                String?   @map("gpu_demand_notes") @db.Text
  
  // Category 8: GPU Type
  gpuType                       String?   @map("gpu_type") @db.VarChar(50)
  gpuTypeScore                  Int?      @map("gpu_type_score")
  gpuTypeNotes                  String?   @map("gpu_type_notes") @db.Text
  
  // Category 9: Deployment Scale
  deploymentScale               String?   @map("deployment_scale") @db.VarChar(50)
  deploymentScaleScore          Int?      @map("deployment_scale_score")
  deploymentScaleNotes          String?   @map("deployment_scale_notes") @db.Text
  
  // Category 10: Govt Programs
  govtPrograms                  String?   @map("govt_programs") @db.VarChar(50)
  govtProgramsScore             Int?      @map("govt_programs_score")
  govtProgramsNotes             String?   @map("govt_programs_notes") @db.Text
  
  // Category 11: FEDRAMP Certification
  fedrampCertification          String?   @map("fedramp_certification") @db.VarChar(50)
  fedrampCertificationScore     Int?      @map("fedramp_certification_score")
  fedrampCertificationNotes     String?   @map("fedramp_certification_notes") @db.Text
  
  // Category 12: Willingness to Share
  willingnessToShare            String?   @map("willingness_to_share") @db.VarChar(100)
  willingnessToShareScore       Int?      @map("willingness_to_share_score")
  willingnessToShareNotes       String?   @map("willingness_to_share_notes") @db.Text
  
  // Category 13: Contract Value
  contractValue                 String?   @map("contract_value") @db.VarChar(20)
  contractValueScore            Int?      @map("contract_value_score")
  contractValueNotes            String?   @map("contract_value_notes") @db.Text
  
  // Category 14: Startup Funding
  startupFunding                String?   @map("startup_funding") @db.VarChar(20)
  startupFundingScore           Int?      @map("startup_funding_score")
  startupFundingNotes           String?   @map("startup_funding_notes") @db.Text
  
  // Category 15: Annual Revenue
  annualRevenueLevel            String?   @map("annual_revenue_level") @db.VarChar(20)
  annualRevenueScore            Int?      @map("annual_revenue_score")
  annualRevenueNotes            String?   @map("annual_revenue_notes") @db.Text
  
  // Calculated fields
  totalScore                    Int?      @map("total_score")
  
  // Metadata
  createdAt                     DateTime  @default(now()) @map("created_at")
  updatedAt                     DateTime? @updatedAt @map("updated_at")
  isActive                      Boolean   @default(true) @map("is_active")
  
  // Relations
  partner                       Partner   @relation(fields: [partnerId], references: [id], onDelete: Cascade)
  
  @@map("genai_scorecards")
  @@index([partnerId])
  @@index([assessmentDate])
  @@index([totalScore])
}

// Add to your existing Partner model:
model Partner {
  // ... existing fields ...
  
  genaiScorecards               GenAIScorecard[]
}
```

Then run:
```bash
npx prisma generate
```

**Usage:**
```typescript
// Create scorecard
const scorecard = await prisma.genAIScorecard.create({
  data: {
    partnerId: 1,
    assessedBy: "Jane Doe",
    useCaseType: "Needle Moving Use Case(s)",
    useCaseScore: 10,
    // ... other fields
  },
});

// Get partner with scorecards
const partner = await prisma.partner.findUnique({
  where: { id: 1 },
  include: { genaiScorecards: true },
});

// Calculate total (you'll need to implement this)
function calculateTotal(scorecard) {
  return (
    (scorecard.useCaseScore || 0) +
    (scorecard.journeyReadinessScore || 0) +
    // ... sum all 15 scores
  );
}
```

---

## 🎯 Recommendation

**Use Option A (FastAPI Endpoints)** because:

1. ✅ **Less Code**: All business logic already implemented
2. ✅ **Consistency**: Same approach for all features
3. ✅ **Maintainability**: Single source of truth
4. ✅ **Features**: Progress tracking, analytics, filtering built-in
5. ✅ **Updates**: Future enhancements automatic

**When to use Option B:**
- You need offline access to data
- You're building complex Prisma queries with joins
- Performance is critical (direct DB faster than API calls)

---

## 📊 Database Schema Reference

The table is already created in PostgreSQL:

```sql
-- Table: genai_scorecards
-- Columns: 54 total
-- Indexes: partner_id, assessment_date, total_score
-- Foreign Keys: partners(id) ON DELETE CASCADE
```

**Connection details** (from your WEB_PORTAL_REQUIREMENTS.md):
- Host: localhost:5432
- Database: nvidia_partner_db
- User: postgres
- Password: password

---

## 📚 Documentation Files

1. **GENAI_SCORECARD_IMPLEMENTATION.md** - Complete implementation details
2. **GENAI_SCORECARD_API_GUIDE.md** - API endpoint reference with examples
3. **GENAI_SCORECARD_COMPLETE.md** - Summary and testing checklist
4. **SCHEMA_DOCUMENTATION.md** - Database schema (updated with scorecard table)

---

## 🔗 Example Integration

### React/Next.js Component Example

```typescript
// app/partners/[id]/scorecard/page.tsx
import { useEffect, useState } from 'react';

export default function PartnerScorecardPage({ params }) {
  const [scorecards, setScorecards] = useState([]);
  const [stats, setStats] = useState(null);
  
  useEffect(() => {
    // Fetch partner's scorecards
    fetch(`http://localhost:8000/api/v1/genai-scorecards/partner/${params.id}`)
      .then(res => res.json())
      .then(data => setScorecards(data));
    
    // Fetch overall statistics
    fetch('http://localhost:8000/api/v1/genai-scorecards/statistics/overview')
      .then(res => res.json())
      .then(data => setStats(data));
  }, [params.id]);
  
  return (
    <div>
      <h1>GenAI Scorecard</h1>
      
      {/* Latest scorecard */}
      {scorecards[0] && (
        <div>
          <h2>Latest Assessment</h2>
          <p>Date: {scorecards[0].assessment_date}</p>
          <p>Score: {scorecards[0].total_score} / 150</p>
          <p>Assessed by: {scorecards[0].assessed_by}</p>
        </div>
      )}
      
      {/* Progress chart */}
      <div>
        <h2>Progress Over Time</h2>
        {/* Render chart using scorecards array */}
      </div>
      
      {/* Statistics */}
      {stats && (
        <div>
          <h2>Ecosystem Overview</h2>
          <p>Average Score: {stats.average_score}</p>
          <p>Partners Assessed: {stats.total_partners_assessed}</p>
        </div>
      )}
    </div>
  );
}
```

---

## 🚀 Getting Started

### If using FastAPI endpoints:

1. Ensure backend is running:
   ```bash
   docker compose up -d
   ```

2. Test endpoints:
   ```bash
   curl http://localhost:8000/api/v1/genai-scorecards/statistics/overview
   ```

3. View API docs:
   http://localhost:8000/docs

4. Integrate into your portal!

### If using Prisma:

1. Add model to your `schema.prisma`
2. Run `npx prisma generate`
3. Start querying!

---

## 💬 Questions?

- **Database Schema**: See `SCHEMA_DOCUMENTATION.md`
- **API Reference**: See `GENAI_SCORECARD_API_GUIDE.md`
- **Implementation**: See `GENAI_SCORECARD_IMPLEMENTATION.md`
- **Slack**: #database-team
- **Email**: database-team@nvidia.com

---

**TL;DR**: You have TWO codebases accessing ONE database. The FastAPI backend (Python) created the scorecard. You can either:
- **A) Use the FastAPI endpoints** (recommended) ✅
- **B) Add to your Prisma schema** (for direct DB access)

*Both work! Option A is easier and has more features built-in.*

