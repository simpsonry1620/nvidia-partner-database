"""
MCP API Key Management Endpoints

Provides CRUD operations for managing MCP API keys.
Requires SYSTEM_ADMIN role for access.
"""

from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel, Field
import secrets
import hashlib

from app.db.database import get_db
from app.models.mcp_api_key import MCPAPIKey
from app.models.user import User
from app.models.enums import UserRole


router = APIRouter(prefix="/mcp-keys", tags=["mcp-keys"])


# TODO: Replace with actual JWT authentication when implemented
def get_current_user(db: Session = Depends(get_db)) -> User:
    """
    Placeholder for user authentication
    
    In production, this should:
    1. Extract JWT token from Authorization header
    2. Validate token
    3. Load user from database
    4. Return user object
    
    For now, returns a mock admin user for development
    """
    # For development: return a mock admin user
    # In production, this should validate JWT and load real user
    mock_admin = User(
        id=1,
        email="admin@nvidia.com",
        name="Admin User",
        role=UserRole.SYSTEM_ADMIN,
        is_active=True
    )
    return mock_admin


# Pydantic Schemas
class MCPAPIKeyCreate(BaseModel):
    """Schema for creating a new API key"""
    key_name: str = Field(..., min_length=3, max_length=255, description="Unique name for the API key")
    description: Optional[str] = Field(None, max_length=1000, description="Description of the key's purpose")
    permissions: List[str] = Field(default=["read"], description="Permissions: read, write")
    rate_limit: int = Field(default=100, ge=1, le=10000, description="Requests per minute limit")
    expires_days: Optional[int] = Field(None, ge=1, le=3650, description="Days until expiration (optional)")


class MCPAPIKeyUpdate(BaseModel):
    """Schema for updating an existing API key"""
    description: Optional[str] = Field(None, max_length=1000)
    permissions: Optional[List[str]] = None
    rate_limit: Optional[int] = Field(None, ge=1, le=10000)
    is_active: Optional[bool] = None


class MCPAPIKeyResponse(BaseModel):
    """Schema for API key response (without full key)"""
    id: int
    key_name: str
    key_prefix: str
    description: Optional[str]
    permissions: List[str]
    rate_limit: int
    created_by: Optional[int]
    expires_at: Optional[datetime]
    last_used_at: Optional[datetime]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MCPAPIKeyCreateResponse(BaseModel):
    """Schema for API key creation response (includes full key once)"""
    id: int
    key_name: str
    api_key: str  # Full key - only shown once!
    key_prefix: str
    description: Optional[str]
    permissions: List[str]
    rate_limit: int
    expires_at: Optional[datetime]
    created_at: datetime
    warning: str = "Save this API key now. You won't be able to see it again!"


class MCPAPIKeyStats(BaseModel):
    """Statistics for an API key"""
    key_id: int
    key_name: str
    requests_last_hour: int
    requests_last_day: int
    requests_last_week: int
    last_used_at: Optional[datetime]


# Helper Functions
def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Require SYSTEM_ADMIN role"""
    if current_user.role != UserRole.SYSTEM_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only SYSTEM_ADMIN users can manage API keys"
        )
    return current_user


def generate_api_key() -> str:
    """Generate a secure random API key"""
    return f"mcp_{secrets.token_urlsafe(32)}"


def hash_api_key(api_key: str) -> str:
    """Hash an API key for secure storage"""
    return hashlib.sha256(api_key.encode()).hexdigest()


def validate_permissions(permissions: List[str]) -> bool:
    """Validate permission list"""
    valid_permissions = {"read", "write"}
    return all(p in valid_permissions for p in permissions)


# API Endpoints
@router.post("/", response_model=MCPAPIKeyCreateResponse, status_code=status.HTTP_201_CREATED)
def create_api_key(
    key_data: MCPAPIKeyCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Create a new MCP API key
    
    **Requires:** SYSTEM_ADMIN role
    
    **Note:** The full API key is only shown once during creation.
    Store it securely as it cannot be retrieved later.
    """
    # Validate permissions
    if not validate_permissions(key_data.permissions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid permissions. Allowed: read, write"
        )
    
    # Check if key name already exists
    existing_key = db.query(MCPAPIKey).filter(
        MCPAPIKey.key_name == key_data.key_name,
        MCPAPIKey.is_active == True
    ).first()
    
    if existing_key:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"API key with name '{key_data.key_name}' already exists"
        )
    
    # Generate API key
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)
    key_prefix = api_key[:12]  # Show first 12 chars (mcp_ + 8 chars)
    
    # Calculate expiration
    expires_at = None
    if key_data.expires_days:
        expires_at = datetime.utcnow() + timedelta(days=key_data.expires_days)
    
    # Create database record
    db_key = MCPAPIKey(
        key_name=key_data.key_name,
        key_hash=key_hash,
        key_prefix=key_prefix,
        description=key_data.description,
        permissions=key_data.permissions,
        rate_limit=key_data.rate_limit,
        created_by=current_user.id,
        expires_at=expires_at
    )
    
    db.add(db_key)
    db.commit()
    db.refresh(db_key)
    
    # Return response with full API key (only time it's shown)
    return MCPAPIKeyCreateResponse(
        id=db_key.id,
        key_name=db_key.key_name,
        api_key=api_key,
        key_prefix=db_key.key_prefix,
        description=db_key.description,
        permissions=db_key.permissions,
        rate_limit=db_key.rate_limit,
        expires_at=db_key.expires_at,
        created_at=db_key.created_at
    )


@router.get("/", response_model=List[MCPAPIKeyResponse])
def list_api_keys(
    skip: int = 0,
    limit: int = 100,
    include_inactive: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    List all MCP API keys
    
    **Requires:** SYSTEM_ADMIN role
    """
    query = db.query(MCPAPIKey)
    
    if not include_inactive:
        query = query.filter(MCPAPIKey.is_active == True)
    
    keys = query.order_by(MCPAPIKey.created_at.desc()).offset(skip).limit(limit).all()
    return keys


@router.get("/{key_id}", response_model=MCPAPIKeyResponse)
def get_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get details of a specific API key
    
    **Requires:** SYSTEM_ADMIN role
    """
    db_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_id).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key with ID {key_id} not found"
        )
    
    return db_key


@router.put("/{key_id}", response_model=MCPAPIKeyResponse)
def update_api_key(
    key_id: int,
    key_update: MCPAPIKeyUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Update an existing API key
    
    **Requires:** SYSTEM_ADMIN role
    
    **Note:** The actual API key cannot be changed. To rotate a key, delete and create a new one.
    """
    db_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_id).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key with ID {key_id} not found"
        )
    
    # Validate permissions if provided
    if key_update.permissions and not validate_permissions(key_update.permissions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid permissions. Allowed: read, write"
        )
    
    # Update fields
    update_data = key_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_key, field, value)
    
    db.commit()
    db.refresh(db_key)
    
    return db_key


@router.delete("/{key_id}", status_code=status.HTTP_200_OK)
def delete_api_key(
    key_id: int,
    hard_delete: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Delete (deactivate) an API key
    
    **Requires:** SYSTEM_ADMIN role
    
    By default, performs a soft delete (sets is_active=False).
    Set hard_delete=True to permanently remove the key from the database.
    """
    db_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_id).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key with ID {key_id} not found"
        )
    
    if hard_delete:
        db.delete(db_key)
        message = f"API key '{db_key.key_name}' permanently deleted"
    else:
        db_key.is_active = False
        message = f"API key '{db_key.key_name}' deactivated"
    
    db.commit()
    
    return {
        "success": True,
        "message": message,
        "key_id": key_id,
        "key_name": db_key.key_name
    }


@router.post("/{key_id}/rotate", response_model=MCPAPIKeyCreateResponse)
def rotate_api_key(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Rotate an API key (deactivate old, create new with same settings)
    
    **Requires:** SYSTEM_ADMIN role
    
    This creates a new API key with the same settings and deactivates the old one.
    The new key is returned (only shown once).
    """
    old_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_id).first()
    
    if not old_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key with ID {key_id} not found"
        )
    
    # Generate new API key
    api_key = generate_api_key()
    key_hash = hash_api_key(api_key)
    key_prefix = api_key[:12]
    
    # Create new key with same settings
    new_key = MCPAPIKey(
        key_name=f"{old_key.key_name}_rotated_{datetime.utcnow().strftime('%Y%m%d')}",
        key_hash=key_hash,
        key_prefix=key_prefix,
        description=f"Rotated from '{old_key.key_name}' - {old_key.description or ''}",
        permissions=old_key.permissions,
        rate_limit=old_key.rate_limit,
        created_by=current_user.id,
        expires_at=old_key.expires_at
    )
    
    # Deactivate old key
    old_key.is_active = False
    
    db.add(new_key)
    db.commit()
    db.refresh(new_key)
    
    return MCPAPIKeyCreateResponse(
        id=new_key.id,
        key_name=new_key.key_name,
        api_key=api_key,
        key_prefix=new_key.key_prefix,
        description=new_key.description,
        permissions=new_key.permissions,
        rate_limit=new_key.rate_limit,
        expires_at=new_key.expires_at,
        created_at=new_key.created_at
    )


@router.get("/{key_id}/stats", response_model=MCPAPIKeyStats)
def get_api_key_stats(
    key_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """
    Get usage statistics for an API key
    
    **Requires:** SYSTEM_ADMIN role
    
    **Note:** This is a placeholder. Actual usage tracking would require
    logging API requests to a separate table or external analytics system.
    """
    db_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_id).first()
    
    if not db_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"API key with ID {key_id} not found"
        )
    
    # Placeholder stats - in production, query from request logs
    return MCPAPIKeyStats(
        key_id=db_key.id,
        key_name=db_key.key_name,
        requests_last_hour=0,
        requests_last_day=0,
        requests_last_week=0,
        last_used_at=db_key.last_used_at
    )

