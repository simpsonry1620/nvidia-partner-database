"""
MCP API Key Model

Database model for storing and managing MCP API keys.
"""

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.db.database import Base


class MCPAPIKey(Base):
    """MCP API Key model for database storage"""
    
    __tablename__ = "mcp_api_keys"
    
    id = Column(Integer, primary_key=True, index=True)
    key_name = Column(String(255), nullable=False, unique=True, index=True)
    key_hash = Column(String(255), nullable=False, unique=True, index=True)
    key_prefix = Column(String(20), nullable=False)  # First 8 chars for display
    description = Column(Text, nullable=True)
    permissions = Column(JSON, nullable=False, default=["read"])  # ["read", "write"]
    rate_limit = Column(Integer, nullable=False, default=100)
    created_by = Column(Integer, nullable=True)  # User ID who created the key
    expires_at = Column(DateTime(timezone=True), nullable=True)
    last_used_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<MCPAPIKey(id={self.id}, key_name='{self.key_name}', permissions={self.permissions})>"

