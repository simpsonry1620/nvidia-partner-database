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
    
    Email is stored ONLY in this table (removed from account_managers for clean
    separation between business entities and authentication).
    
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
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), nullable=True)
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

