# Remove Email from Account Managers - Migration Plan

**Decision:** Remove email field from `account_managers` table  
**Rationale:** Not all account managers will be users. Email is for authentication only.  
**Date:** October 1, 2025

---

## 🎯 Architecture Improvement

This change creates a **cleaner separation of concerns**:

### Before (Data Duplication)
```
┌─────────────────────────┐     ┌─────────────────────────┐
│   account_managers      │     │         users           │
├─────────────────────────┤     ├─────────────────────────┤
│ id: 1                   │     │ id: 1                   │
│ email: john@nvidia.com  │     │ email: john@nvidia.com  │ ❌ Duplicate
│ name: John Smith        │     │ name: John Smith        │
└─────────────────────────┘     └─────────────────────────┘
```

### After (Clean Architecture) ✅
```
┌─────────────────────────┐     ┌─────────────────────────┐
│   account_managers      │←────│         users           │
├─────────────────────────┤     ├─────────────────────────┤
│ id: 1                   │     │ id: 1                   │
│ name: John Smith        │     │ email: john@nvidia.com  │ ✅ Single source
│ role: ACCOUNT_MANAGER   │     │ password_hash: ...      │
│ territory: West Coast   │     │ role: EDITOR            │
│ (business data)         │     │ account_manager_id: 1   │
└─────────────────────────┘     └─────────────────────────┘
```

**Key Insight:**
- `account_managers` = Business entities (who they are in the org)
- `users` = Authentication credentials (how they log in)
- Not every account manager needs to log in
- Email is authentication data, not business data

---

## 📊 Impact Analysis

### ✅ Benefits
1. **Eliminates data duplication** - Email only exists in users table
2. **Clear separation** - Business entities vs authentication
3. **Flexibility** - Account managers don't need to be users
4. **Single source of truth** - Email managed in one place
5. **Better security** - Authentication data isolated from business data

### ⚠️ Changes Required
1. Database schema (remove column)
2. SQLAlchemy model
3. Pydantic schemas
4. API endpoints (remove email validation)
5. Documentation

### 🔍 Data Migration Considerations
- **Existing data**: If account_managers table has existing email data, we need to decide:
  - Option A: Create users for all existing account managers
  - Option B: Lose the email data (acceptable if not in production)
  - Option C: Export emails first, create users manually later

---

## 🚀 Migration Steps

### Step 1: Backup Existing Data

```bash
# Backup account_managers table
docker compose exec postgres pg_dump -U postgres -d nvidia_partner_db -t account_managers > backup_account_managers.sql

# Export emails if needed
docker compose exec postgres psql -U postgres -d nvidia_partner_db -c "\pset pager 0" -c "SELECT id, name, email FROM account_managers WHERE email IS NOT NULL;" > account_manager_emails.csv
```

### Step 2: Create Alembic Migration

```python
# alembic/versions/remove_email_from_account_managers.py
"""remove email from account_managers

Revision ID: remove_email_from_account_managers
Revises: add_account_manager_system
Create Date: 2025-10-01 14:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'remove_email_from_account_managers'
down_revision = 'add_account_manager_system'
branch_labels = None
depends_on = None


def upgrade():
    # Drop the unique index on email first
    op.drop_index('ix_account_managers_email', table_name='account_managers')
    
    # Drop the email column
    op.drop_column('account_managers', 'email')


def downgrade():
    # Add email column back (as nullable to handle existing data)
    op.add_column('account_managers',
        sa.Column('email', sa.String(length=255), nullable=True)
    )
    
    # Recreate the index (but not unique since we'd have NULLs)
    op.create_index('ix_account_managers_email', 'account_managers', ['email'], unique=False)
```

### Step 3: Update SQLAlchemy Model

```python
# app/models/account_manager.py
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Enum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import AccountManagerRole


class AccountManager(Base):
    """
    Account Manager Model
    
    Stores information about NVIDIA account managers who manage partner and customer relationships.
    Account managers are business entities and may or may not have user accounts for web portal access.
    
    Authentication: Account managers who need to log in will have a linked user record in the users table.
    
    Relationships:
    - One-to-one with users (optional, via users.account_manager_id foreign key)
    - One-to-many with subscriptions (account managers can have multiple report subscriptions)
    - Many-to-many with partners (through account_manager_partners)
    - Many-to-many with customers (through account_manager_customers)
    
    Business Rules:
    - Name is required
    - Email removed (authentication handled via users table)
    - Each account manager can be assigned to multiple partners and customers
    - Account managers can subscribe to different types of reports
    - Role determines business responsibilities and report permissions
    """
    __tablename__ = "account_managers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    # email REMOVED - now in users table for authentication
    phone = Column(String(50))
    
    # Account manager specific fields
    role = Column(Enum(AccountManagerRole), nullable=False)
    territory = Column(String(255))  # Geographic territory or market segment
    manager_since = Column(DateTime)  # When they became an account manager
    
    # Contact information
    office_location = Column(String(255))
    timezone = Column(String(50))
    
    # Performance metrics
    total_partners_managed = Column(Integer, default=0)
    total_customers_managed = Column(Integer, default=0)
    
    # Preferences and settings
    preferred_report_frequency = Column(String(50), default="Monthly")
    notification_preferences = Column(Text)  # JSON string for notification settings
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Boolean, default=True)
    
    # Relationships
    subscriptions = relationship("Subscription", back_populates="account_manager")
    managed_partners = relationship("AccountManagerPartner", back_populates="account_manager")
    managed_customers = relationship("AccountManagerCustomer", back_populates="account_manager")
    # Note: user_account relationship is defined in User model via backref
    
    def __repr__(self):
        return f"<AccountManager(id={self.id}, name='{self.name}', role='{self.role}')>"
```

### Step 4: Update Pydantic Schemas

```python
# app/api/schemas.py - Update AccountManagerBase

class AccountManagerBase(BaseModel):
    """Base schema for Account Manager (email removed)"""
    name: str
    # email REMOVED - authentication handled in users table
    phone: Optional[str] = None
    role: AccountManagerRole
    territory: Optional[str] = None
    manager_since: Optional[datetime] = None
    office_location: Optional[str] = None
    timezone: Optional[str] = None
    total_partners_managed: Optional[int] = 0
    total_customers_managed: Optional[int] = 0
    preferred_report_frequency: Optional[str] = "Monthly"
    notification_preferences: Optional[str] = None


class AccountManagerCreate(AccountManagerBase):
    """Create schema - no email required"""
    pass


class AccountManagerUpdate(BaseModel):
    """Update schema - all fields optional"""
    name: Optional[str] = None
    # email REMOVED
    phone: Optional[str] = None
    role: Optional[AccountManagerRole] = None
    territory: Optional[str] = None
    manager_since: Optional[datetime] = None
    office_location: Optional[str] = None
    timezone: Optional[str] = None
    total_partners_managed: Optional[int] = None
    total_customers_managed: Optional[int] = None
    preferred_report_frequency: Optional[str] = None
    notification_preferences: Optional[str] = None


class AccountManager(AccountManagerBase):
    """Response schema with metadata"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    is_active: bool
    
    class Config:
        orm_mode = True
```

### Step 5: Update API Endpoints

```python
# app/api/account_managers.py - Remove email validation

@router.post("/account-managers/", response_model=AccountManagerSchema, status_code=status.HTTP_201_CREATED)
def create_account_manager(
    account_manager: AccountManagerCreate,
    db: Session = Depends(get_db)
):
    """Create a new account manager"""
    # EMAIL CHECK REMOVED - no longer needed
    
    db_account_manager = AccountManager(**account_manager.dict())
    db.add(db_account_manager)
    db.commit()
    db.refresh(db_account_manager)
    return db_account_manager


@router.put("/account-managers/{account_manager_id}", response_model=AccountManagerSchema)
def update_account_manager(
    account_manager_id: int,
    account_manager_update: AccountManagerUpdate,
    db: Session = Depends(get_db)
):
    """Update account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    # EMAIL VALIDATION REMOVED - no longer needed
    
    # Update fields
    update_data = account_manager_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(account_manager, field, value)
    
    db.commit()
    db.refresh(account_manager)
    return account_manager
```

---

## 🔄 Updated Users Table Implementation

With email removed from account_managers, the users table becomes even more important:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,           -- ⭐ ONLY place for email now
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    role "UserRole" NOT NULL DEFAULT 'VIEWER',
    
    -- Link to account_managers (optional)
    account_manager_id INTEGER UNIQUE REFERENCES account_managers(id) ON DELETE SET NULL,
    
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMPTZ
);
```

**Key Points:**
- Email exists ONLY in users table
- Account managers who need to log in get a linked user record
- Name can be synced from account_managers via trigger
- No more email duplication concerns!

---

## 📝 Updated Documentation

### Schema Documentation Update

```markdown
### account_managers - Account Manager Information

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | Integer | ✅ | Primary key, auto-increment |
| `name` | String(255) | ✅ | Account manager name |
| ~~`email`~~ | ~~String(255)~~ | ~~✅~~ | **REMOVED** - Use users table for authentication |
| `phone` | String(50) | ❌ | Contact phone number |
| `role` | Enum(AccountManagerRole) | ✅ | Account manager role |
| ... | ... | ... | ... |

**Authentication:**
Account managers who need web portal access should have a linked record in the `users` table 
with `account_manager_id` foreign key.
```

---

## 🧪 Testing Plan

### Test 1: Create Account Manager Without Email
```bash
curl -X POST http://localhost:8000/api/v1/account-managers/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "role": "ACCOUNT_MANAGER",
    "territory": "East Coast"
  }'
```
✅ Should succeed (no email required)

### Test 2: Create User Linked to Account Manager
```bash
# First create account manager
AM_ID=1

# Then create user linked to that account manager
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "jane.smith@nvidia.com",
    "password": "SecurePass123!",
    "name": "Jane Smith",
    "role": "EDITOR",
    "account_manager_id": 1
  }'
```
✅ Email now stored only in users table

### Test 3: Query Account Manager (No Email in Response)
```bash
curl http://localhost:8000/api/v1/account-managers/1
```
Expected response:
```json
{
  "id": 1,
  "name": "Jane Smith",
  "phone": null,
  "role": "ACCOUNT_MANAGER",
  "territory": "East Coast",
  ...
  // No email field
}
```

### Test 4: Get User Email via JOIN
```sql
-- Query to get account manager with email (if they have user account)
SELECT 
    am.id,
    am.name,
    am.role,
    am.territory,
    u.email,
    u.last_login
FROM account_managers am
LEFT JOIN users u ON u.account_manager_id = am.id
WHERE am.id = 1;
```

---

## 🎯 Implementation Checklist

- [ ] **Backup Data**
  - [ ] Export account_managers table
  - [ ] Export existing emails (if needed for migration)

- [ ] **Database Changes**
  - [ ] Create Alembic migration
  - [ ] Test migration on development database
  - [ ] Verify rollback works

- [ ] **Code Changes**
  - [ ] Update AccountManager model
  - [ ] Update AccountManagerBase schema
  - [ ] Update AccountManagerUpdate schema
  - [ ] Remove email validation from create endpoint
  - [ ] Remove email validation from update endpoint
  - [ ] Update model docstrings

- [ ] **Testing**
  - [ ] Test creating account manager without email
  - [ ] Test updating account manager
  - [ ] Test creating user linked to account manager
  - [ ] Verify API responses don't include email
  - [ ] Test backward compatibility

- [ ] **Documentation**
  - [ ] Update SCHEMA_DOCUMENTATION.md
  - [ ] Update ACCOUNT_MANAGER_SUBSCRIPTION_SYSTEM.md
  - [ ] Update API documentation
  - [ ] Add migration notes

- [ ] **Data Migration (if needed)**
  - [ ] Create users for existing account managers with emails
  - [ ] Link users to account managers
  - [ ] Verify all emails preserved in users table

---

## 🔄 Name Synchronization

**Question:** Should we sync the name field from account_managers to users?

### Option 1: Sync Name on User Creation
```python
# When creating user with account_manager_id, copy name from account_manager
if user.account_manager_id:
    account_manager = db.query(AccountManager).filter(...).first()
    user.name = account_manager.name  # ✅ Always in sync
```

### Option 2: Allow Different Names
```python
# Keep names separate
# users.name = "Jane Smith" (preferred name for login)
# account_managers.name = "Jane A. Smith" (official business name)
```

**Recommendation:** Option 1 (sync on creation) to avoid confusion.

---

## 📞 Communication Plan

### Notify Web Portal Team

**Message:**
```
Hi Web Portal Team,

We've updated the authentication implementation based on architectural review:

✅ REMOVED email from account_managers table
✅ Email now ONLY exists in users table
✅ account_managers are business entities (may or may not have user accounts)
✅ users.account_manager_id links to account_managers when needed

This eliminates data duplication and creates cleaner separation between 
authentication (users) and business entities (account_managers).

Benefits:
- No email duplication issues
- Account managers don't need user accounts unless they log in
- Single source of truth for email addresses
- Cleaner architecture

Let us know if you have any questions!
```

---

## 🎓 Final Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                    CLEAN ARCHITECTURE                         │
├──────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌─────────────────────┐         ┌─────────────────────┐    │
│  │  account_managers   │◄────────│       users         │    │
│  ├─────────────────────┤         ├─────────────────────┤    │
│  │ Business Entity     │         │ Authentication      │    │
│  ├─────────────────────┤         ├─────────────────────┤    │
│  │ id                  │         │ id                  │    │
│  │ name                │         │ email ⭐            │    │
│  │ role (business)     │         │ password_hash       │    │
│  │ territory           │         │ role (web access)   │    │
│  │ office_location     │         │ account_manager_id  │    │
│  │ phone               │         │ last_login          │    │
│  │ metrics             │         │ is_active           │    │
│  └─────────────────────┘         └─────────────────────┘    │
│           │                                                   │
│           │                                                   │
│           ├──► subscriptions (report subscriptions)          │
│           ├──► account_manager_partners                      │
│           └──► account_manager_customers                     │
│                                                               │
└──────────────────────────────────────────────────────────────┘

Legend:
⭐ Email stored ONLY in users table
◄─ Foreign key relationship
```

---

*Migration Plan: Remove Email from Account Managers*  
*Status: Ready for implementation*  
*Date: October 1, 2025*

