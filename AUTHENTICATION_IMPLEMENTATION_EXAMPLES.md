# Authentication Implementation Examples

This document provides code examples for implementing each authentication option.

---

## 🎯 Option 2: Separate Users + Foreign Key (RECOMMENDED)

### SQL Migration Script

```sql
-- =============================================================================
-- Migration: Add Users Table for Web Portal Authentication
-- Option 2: Separate table with foreign key to account_managers
-- =============================================================================

-- Create UserRole enum
CREATE TYPE "UserRole" AS ENUM (
    'SYSTEM_ADMIN',  -- Can create users + full access
    'EDITOR',        -- Can create/modify partners and customers
    'VIEWER'         -- Read-only + POS report processing
);

-- Create users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    role "UserRole" NOT NULL DEFAULT 'VIEWER',
    
    -- Link to account_managers (optional)
    account_manager_id INTEGER UNIQUE REFERENCES account_managers(id) ON DELETE SET NULL,
    
    -- Audit fields
    is_active BOOLEAN NOT NULL DEFAULT true,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMPTZ,
    
    -- Ensure account_manager_id is unique (one user per account manager)
    CONSTRAINT unique_account_manager UNIQUE (account_manager_id)
);

-- Create indexes
CREATE INDEX ix_users_id ON users(id);
CREATE INDEX ix_users_email ON users(email);
CREATE INDEX ix_users_account_manager_id ON users(account_manager_id);
CREATE INDEX ix_users_role ON users(role);

-- Add comment
COMMENT ON TABLE users IS 'Web portal user accounts for authentication and authorization';
COMMENT ON COLUMN users.account_manager_id IS 'Optional link to account_managers table for NVIDIA staff';

-- Create function to sync email changes from account_managers to users
CREATE OR REPLACE FUNCTION sync_account_manager_to_user()
RETURNS TRIGGER AS $$
BEGIN
    -- If account manager email or name changes, update linked user
    IF (TG_OP = 'UPDATE' AND (OLD.email != NEW.email OR OLD.name != NEW.name)) THEN
        UPDATE users
        SET 
            email = NEW.email,
            name = NEW.name,
            updated_at = CURRENT_TIMESTAMP
        WHERE account_manager_id = NEW.id;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Create trigger
CREATE TRIGGER sync_account_manager_email_to_user
    AFTER UPDATE ON account_managers
    FOR EACH ROW
    EXECUTE FUNCTION sync_account_manager_to_user();

-- Insert initial system administrator
-- Password is: ChangeMe123! (MUST be changed after first login)
INSERT INTO users (email, password_hash, name, role, is_active)
VALUES (
    'admin@nvidia.com',
    '$2a$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWHvJa8i',
    'System Administrator',
    'SYSTEM_ADMIN',
    true
);

-- =============================================================================
-- Rollback Script
-- =============================================================================

/*
-- To rollback this migration:

DROP TRIGGER IF EXISTS sync_account_manager_email_to_user ON account_managers;
DROP FUNCTION IF EXISTS sync_account_manager_to_user();
DROP TABLE IF EXISTS users CASCADE;
DROP TYPE IF EXISTS "UserRole" CASCADE;

-- Note: This will delete all user accounts. Backup first!
*/
```

### Python/SQLAlchemy Model

```python
# app/models/user.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
from app.models.enums import UserRole


class User(Base):
    """
    User Model for Web Portal Authentication
    
    Represents users who can log into the web portal. Users may optionally
    be linked to account managers (NVIDIA staff) via the account_manager_id field.
    
    Relationships:
    - Optional one-to-one with account_managers (for NVIDIA staff users)
    
    Business Rules:
    - Email addresses must be unique
    - Passwords are stored as bcrypt hashes (never plaintext)
    - role determines web portal permissions
    - account_manager_id is optional (NULL for external users)
    - Each account manager can have at most one user account
    
    Permission Levels:
    - SYSTEM_ADMIN: Can create/manage users and has full access
    - EDITOR: Can create/modify partners and customers
    - VIEWER: Read-only access and report processing
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.VIEWER, index=True)
    
    # Optional link to account_managers table (for NVIDIA staff)
    account_manager_id = Column(
        Integer,
        ForeignKey("account_managers.id", ondelete="SET NULL"),
        unique=True,
        nullable=True,
        index=True
    )
    
    # Audit fields
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=False)
    last_login = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    account_manager = relationship(
        "AccountManager",
        foreign_keys=[account_manager_id],
        backref="user_account"
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"
    
    @property
    def is_admin(self):
        """Check if user has admin privileges"""
        return self.role == UserRole.SYSTEM_ADMIN
    
    @property
    def can_edit(self):
        """Check if user can edit partners/customers"""
        return self.role in (UserRole.SYSTEM_ADMIN, UserRole.EDITOR)
    
    @property
    def is_nvidia_staff(self):
        """Check if user is linked to an account manager"""
        return self.account_manager_id is not None
```

### Pydantic Schemas

```python
# app/api/schemas.py (additions)
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from app.models.enums import UserRole


class UserBase(BaseModel):
    """Base schema for User"""
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.VIEWER
    account_manager_id: Optional[int] = None
    is_active: bool = True


class UserCreate(BaseModel):
    """Schema for creating a new user"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=255)
    role: UserRole = UserRole.VIEWER
    account_manager_id: Optional[int] = None
    
    @validator('password')
    def validate_password_strength(cls, v):
        """Validate password meets minimum security requirements"""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserUpdate(BaseModel):
    """Schema for updating a user"""
    email: Optional[EmailStr] = None
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    role: Optional[UserRole] = None
    account_manager_id: Optional[int] = None
    is_active: Optional[bool] = None
    password: Optional[str] = Field(None, min_length=8, max_length=128)
    
    @validator('password')
    def validate_password_strength(cls, v):
        """Validate password meets minimum security requirements"""
        if v is None:
            return v
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v


class UserResponse(UserBase):
    """Schema for user responses (no password)"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]
    
    class Config:
        orm_mode = True


class UserLogin(BaseModel):
    """Schema for user login"""
    email: EmailStr
    password: str


class UserLoginResponse(BaseModel):
    """Schema for login response"""
    user: UserResponse
    token: Optional[str] = None  # For future JWT implementation
    message: str = "Login successful"
```

### FastAPI Endpoints

```python
# app/api/users.py
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
import bcrypt

from app.db.database import get_db
from app.models.user import User
from app.models.account_manager import AccountManager
from app.models.enums import UserRole
from app.api.schemas import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserLogin,
    UserLoginResponse,
)

router = APIRouter(prefix="/users", tags=["users"])


def hash_password(password: str) -> str:
    """Hash a password using bcrypt"""
    salt = bcrypt.gensalt(rounds=12)
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, password_hash: str) -> bool:
    """Verify a password against its hash"""
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Create a new user account
    
    Requires SYSTEM_ADMIN role (add authentication middleware)
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # If account_manager_id provided, verify it exists and isn't already linked
    if user.account_manager_id:
        account_manager = db.query(AccountManager).filter(
            AccountManager.id == user.account_manager_id,
            AccountManager.is_active == True
        ).first()
        if not account_manager:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Account manager not found"
            )
        
        # Check if account manager already has a user account
        existing_link = db.query(User).filter(
            User.account_manager_id == user.account_manager_id
        ).first()
        if existing_link:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Account manager already has a user account"
            )
        
        # Sync email and name from account manager
        user.email = account_manager.email
        user.name = account_manager.name
    
    # Hash password
    password_hash = hash_password(user.password)
    
    # Create user
    db_user = User(
        email=user.email,
        password_hash=password_hash,
        name=user.name,
        role=user.role,
        account_manager_id=user.account_manager_id,
        is_active=True
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.get("/", response_model=List[UserResponse])
def list_users(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    role: Optional[UserRole] = None,
    db: Session = Depends(get_db)
):
    """
    List all users with optional filtering
    
    Requires SYSTEM_ADMIN role (add authentication middleware)
    """
    query = db.query(User)
    
    if active_only:
        query = query.filter(User.is_active == True)
    
    if role:
        query = query.filter(User.role == role)
    
    users = query.offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Get a specific user by ID
    
    Requires authentication (add middleware)
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    """
    Update a user account
    
    Requires SYSTEM_ADMIN role or own account (add authentication middleware)
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    update_data = user_update.dict(exclude_unset=True)
    
    # If password is being updated, hash it
    if 'password' in update_data:
        update_data['password_hash'] = hash_password(update_data.pop('password'))
    
    # If email is being updated, check uniqueness
    if 'email' in update_data and update_data['email'] != db_user.email:
        existing = db.query(User).filter(User.email == update_data['email']).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # If account_manager_id is being updated, validate
    if 'account_manager_id' in update_data:
        if update_data['account_manager_id']:
            account_manager = db.query(AccountManager).filter(
                AccountManager.id == update_data['account_manager_id']
            ).first()
            if not account_manager:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Account manager not found"
                )
    
    # Apply updates
    for key, value in update_data.items():
        setattr(db_user, key, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Soft delete a user (set is_active = False)
    
    Requires SYSTEM_ADMIN role (add authentication middleware)
    """
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    db_user.is_active = False
    db.commit()
    return None


@router.post("/login", response_model=UserLoginResponse)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate a user and return user info
    
    In production, this should return a JWT token
    """
    # Find user by email
    user = db.query(User).filter(
        and_(
            User.email == credentials.email,
            User.is_active == True
        )
    ).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )
    
    # Update last login timestamp
    from datetime import datetime
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    return {
        "user": user,
        "message": "Login successful"
    }
```

### Alembic Migration File

```python
# alembic/versions/add_users_authentication_table.py
"""add users authentication table

Revision ID: add_users_auth
Revises: add_account_manager_system
Create Date: 2025-10-01 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'add_users_auth'
down_revision = 'add_account_manager_system'
branch_labels = None
depends_on = None


def upgrade():
    # Create UserRole enum
    user_role_enum = postgresql.ENUM(
        'SYSTEM_ADMIN',
        'EDITOR',
        'VIEWER',
        name='userrole',
        create_type=True
    )
    user_role_enum.create(op.get_bind(), checkfirst=True)
    
    # Create users table
    op.create_table('users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('password_hash', sa.String(length=255), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('role', user_role_enum, nullable=False, server_default='VIEWER'),
        sa.Column('account_manager_id', sa.Integer(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['account_manager_id'], ['account_managers.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('account_manager_id', name='unique_account_manager'),
        sa.UniqueConstraint('email')
    )
    
    # Create indexes
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_account_manager_id'), 'users', ['account_manager_id'], unique=False)
    op.create_index(op.f('ix_users_role'), 'users', ['role'], unique=False)
    
    # Add table comment
    op.execute("COMMENT ON TABLE users IS 'Web portal user accounts for authentication and authorization'")
    op.execute("COMMENT ON COLUMN users.account_manager_id IS 'Optional link to account_managers table for NVIDIA staff'")
    
    # Create sync function
    op.execute("""
        CREATE OR REPLACE FUNCTION sync_account_manager_to_user()
        RETURNS TRIGGER AS $$
        BEGIN
            IF (TG_OP = 'UPDATE' AND (OLD.email != NEW.email OR OLD.name != NEW.name)) THEN
                UPDATE users
                SET 
                    email = NEW.email,
                    name = NEW.name,
                    updated_at = CURRENT_TIMESTAMP
                WHERE account_manager_id = NEW.id;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    
    # Create trigger
    op.execute("""
        CREATE TRIGGER sync_account_manager_email_to_user
            AFTER UPDATE ON account_managers
            FOR EACH ROW
            EXECUTE FUNCTION sync_account_manager_to_user();
    """)
    
    # Insert initial admin user
    # Password: ChangeMe123!
    op.execute("""
        INSERT INTO users (email, password_hash, name, role, is_active)
        VALUES (
            'admin@nvidia.com',
            '$2a$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYIeWHvJa8i',
            'System Administrator',
            'SYSTEM_ADMIN',
            true
        );
    """)


def downgrade():
    # Drop trigger and function
    op.execute("DROP TRIGGER IF EXISTS sync_account_manager_email_to_user ON account_managers")
    op.execute("DROP FUNCTION IF EXISTS sync_account_manager_to_user()")
    
    # Drop indexes
    op.drop_index(op.f('ix_users_role'), table_name='users')
    op.drop_index(op.f('ix_users_account_manager_id'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    
    # Drop table
    op.drop_table('users')
    
    # Drop enum
    user_role_enum = postgresql.ENUM(
        'SYSTEM_ADMIN',
        'EDITOR',
        'VIEWER',
        name='userrole'
    )
    user_role_enum.drop(op.get_bind(), checkfirst=True)
```

### Update app/main.py

```python
# Add to app/main.py
from app.api import partners, customers_simple, account_managers, reports, subscriptions, industry_hierarchies, users

# Include users router
app.include_router(users.router, prefix="/api/v1")
```

### Update app/models/enums.py

```python
# Add to app/models/enums.py

class UserRole(str, Enum):
    """Web Portal User Roles"""
    SYSTEM_ADMIN = "SYSTEM_ADMIN"  # Can create users + full access
    EDITOR = "EDITOR"              # Can create/modify partners and customers
    VIEWER = "VIEWER"              # Read-only + POS report processing
```

---

## Testing the Implementation

### Test 1: Create Initial Admin User
```bash
# Already created by migration with email: admin@nvidia.com, password: ChangeMe123!

# Test login
curl -X POST http://localhost:8000/api/v1/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@nvidia.com", "password": "ChangeMe123!"}'
```

### Test 2: Create Regular User
```bash
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "viewer@example.com",
    "password": "SecurePass123!",
    "name": "Test Viewer",
    "role": "VIEWER"
  }'
```

### Test 3: Link User to Account Manager
```bash
# First, get an account manager ID
curl http://localhost:8000/api/v1/account-managers/

# Then create user linked to that account manager
curl -X POST http://localhost:8000/api/v1/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "password": "SecurePass123!",
    "role": "EDITOR",
    "account_manager_id": 1
  }'
# Note: email and name will be synced from account_manager
```

### Test 4: Verify Email Sync Trigger
```bash
# Update account manager email
curl -X PUT http://localhost:8000/api/v1/account-managers/1 \
  -H "Content-Type: application/json" \
  -d '{"email": "newemail@nvidia.com"}'

# Verify user email was updated
curl http://localhost:8000/api/v1/users/
# Should show updated email for linked user
```

---

## Security Best Practices Implemented

✅ **Password Hashing**: Bcrypt with cost factor 12  
✅ **Password Validation**: Minimum 8 chars, uppercase, lowercase, digit  
✅ **Email Uniqueness**: Database constraint  
✅ **Soft Deletes**: is_active flag prevents data loss  
✅ **Audit Trail**: created_at, updated_at, last_login timestamps  
✅ **Data Sync**: Trigger ensures email/name consistency  
✅ **Foreign Key**: ON DELETE SET NULL prevents orphaned records  

⚠️ **Still Needed** (for production):
- JWT token generation and validation
- Rate limiting on login endpoint
- Account lockout after failed attempts
- Password reset mechanism
- Email verification
- Session management
- RBAC middleware for protecting endpoints

---

*Implementation guide for Option 2: Separate Users + Foreign Key*  
*Date: October 1, 2025*

