from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime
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
        
        # Optionally sync name from account manager
        if not user.name or user.name == "":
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
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    return {
        "user": user,
        "message": "Login successful"
    }

