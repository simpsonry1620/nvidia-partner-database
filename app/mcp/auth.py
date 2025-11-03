"""
MCP Authentication and Authorization

Manages API keys, rate limiting, and access control for MCP requests.
Supports both environment-based keys and database-stored keys.
"""

import hashlib
import time
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from fastapi import HTTPException, Security, status, Depends
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session


# API Key header scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


class MCPAuthManager:
    """
    Authentication and authorization for MCP requests
    
    Manages API keys, rate limiting, and access control.
    Supports both environment-based keys and database-stored keys.
    """
    
    def __init__(self):
        self.api_keys = self._load_api_keys()
        self.rate_limits = {}  # Track request rates per key
        self.max_requests_per_minute = 100
        self.require_auth = os.getenv("MCP_REQUIRE_AUTH", "false").lower() == "true"
        self.use_database = os.getenv("MCP_USE_DATABASE_KEYS", "true").lower() == "true"
    
    def _load_api_keys(self) -> Dict[str, Dict[str, Any]]:
        """Load API keys from environment configuration"""
        api_keys = {}
        
        # Check for environment variable API keys
        env_keys = os.getenv("MCP_API_KEYS", "")
        if env_keys:
            # Format: key1:read,write;key2:read;key3:read,write
            for key_config in env_keys.split(";"):
                if ":" in key_config:
                    key, perms = key_config.split(":", 1)
                    api_keys[key.strip()] = {
                        "key": key.strip(),
                        "permissions": [p.strip() for p in perms.split(",")],
                        "rate_limit": 100,
                        "expires_at": None
                    }
        
        # Add default demo key if no keys configured
        if not api_keys:
            demo_key = os.getenv("MCP_DEMO_KEY", "demo_key_12345")
            api_keys[demo_key] = {
                "key": demo_key,
                "permissions": ["read", "write"],
                "rate_limit": 100,
                "expires_at": None
            }
        
        return api_keys
    
    def _load_api_keys_from_database(self, db: Session) -> Dict[str, Dict[str, Any]]:
        """Load API keys from database"""
        try:
            from app.models.mcp_api_key import MCPAPIKey
            
            # Query active keys from database
            db_keys = db.query(MCPAPIKey).filter(MCPAPIKey.is_active == True).all()
            
            api_keys = {}
            for db_key in db_keys:
                # Check if key is expired
                if db_key.expires_at and db_key.expires_at < datetime.utcnow():
                    continue
                
                # Store by hash (we'll hash incoming keys to compare)
                api_keys[db_key.key_hash] = {
                    "id": db_key.id,
                    "key_hash": db_key.key_hash,
                    "key_name": db_key.key_name,
                    "permissions": db_key.permissions,
                    "rate_limit": db_key.rate_limit,
                    "expires_at": db_key.expires_at.timestamp() if db_key.expires_at else None
                }
            
            return api_keys
        except Exception as e:
            print(f"Warning: Could not load API keys from database: {e}")
            return {}
    
    def validate_api_key(self, api_key: Optional[str] = None, db: Optional[Session] = None) -> Dict[str, Any]:
        """
        Validate API key and return key info
        
        Raises HTTPException if authentication is required and fails
        """
        # If auth not required and no key provided, allow access
        if not self.require_auth and not api_key:
            return {
                "key": "anonymous",
                "permissions": ["read"],
                "rate_limit": 100,
                "anonymous": True
            }
        
        # If auth required but no key provided, reject
        if self.require_auth and not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="API key required. Provide X-API-Key header.",
                headers={"WWW-Authenticate": "ApiKey"},
            )
        
        # If key provided, validate it
        if api_key:
            # Try database-based validation first if enabled
            if self.use_database and db:
                db_keys = self._load_api_keys_from_database(db)
                key_hash = hashlib.sha256(api_key.encode()).hexdigest()
                
                if key_hash in db_keys:
                    key_info = db_keys[key_hash]
                    
                    # Update last_used_at in database
                    try:
                        from app.models.mcp_api_key import MCPAPIKey
                        db_key = db.query(MCPAPIKey).filter(MCPAPIKey.id == key_info["id"]).first()
                        if db_key:
                            db_key.last_used_at = datetime.utcnow()
                            db.commit()
                    except Exception as e:
                        print(f"Warning: Could not update last_used_at: {e}")
                    
                    # Check rate limit
                    if not self._check_rate_limit(key_hash, key_info.get("rate_limit", 100)):
                        raise HTTPException(
                            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                            detail=f"Rate limit exceeded. Maximum {key_info.get('rate_limit', 100)} requests per minute.",
                        )
                    
                    return {
                        "key": key_hash,
                        "key_name": key_info["key_name"],
                        "permissions": key_info["permissions"],
                        "rate_limit": key_info["rate_limit"]
                    }
            
            # Fallback to environment-based validation
            if not self._validate_api_key(api_key):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or expired API key",
                    headers={"WWW-Authenticate": "ApiKey"},
                )
            
            # Check rate limiting
            if not self._check_rate_limit(api_key):
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Rate limit exceeded. Maximum 100 requests per minute.",
                )
            
            return self.api_keys[api_key]
        
        # Default deny
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
        )
    
    def _validate_api_key(self, api_key: str) -> bool:
        """Validate API key exists and is active (environment-based)"""
        if api_key not in self.api_keys:
            return False
        
        key_info = self.api_keys[api_key]
        
        # Check expiration
        if key_info.get("expires_at") and time.time() > key_info["expires_at"]:
            return False
        
        return True
    
    def _check_rate_limit(self, api_key: str, key_limit: Optional[int] = None) -> bool:
        """Check rate limiting for API key"""
        current_time = time.time()
        minute_ago = current_time - 60
        
        # Clean old rate limit entries
        if api_key in self.rate_limits:
            self.rate_limits[api_key] = [
                req_time for req_time in self.rate_limits[api_key]
                if req_time > minute_ago
            ]
        else:
            self.rate_limits[api_key] = []
        
        # Determine rate limit
        if key_limit is None:
            key_limit = self.api_keys.get(api_key, {}).get("rate_limit", self.max_requests_per_minute)
        
        # Check if under limit
        if len(self.rate_limits[api_key]) >= key_limit:
            return False
        
        # Add current request
        self.rate_limits[api_key].append(current_time)
        return True
    
    def get_permissions(self, api_key: str) -> List[str]:
        """Get permissions for API key"""
        if api_key in self.api_keys:
            return self.api_keys[api_key].get("permissions", [])
        return []
    
    def has_permission(self, api_key: str, permission: str) -> bool:
        """Check if API key has specific permission"""
        permissions = self.get_permissions(api_key)
        return permission in permissions
    
    def get_rate_limit_status(self, api_key: str) -> Dict[str, Any]:
        """Get current rate limit status for API key"""
        current_time = time.time()
        minute_ago = current_time - 60
        
        # Clean old entries
        if api_key in self.rate_limits:
            recent_requests = [
                req_time for req_time in self.rate_limits[api_key]
                if req_time > minute_ago
            ]
        else:
            recent_requests = []
        
        key_limit = self.api_keys.get(api_key, {}).get("rate_limit", self.max_requests_per_minute)
        
        return {
            "requests_used": len(recent_requests),
            "requests_limit": key_limit,
            "requests_remaining": key_limit - len(recent_requests),
            "reset_at": int(current_time + 60)
        }


# Global auth manager instance
auth_manager = MCPAuthManager()


# Dependency for FastAPI endpoints
async def verify_api_key(api_key: Optional[str] = Security(api_key_header)) -> Dict[str, Any]:
    """
    FastAPI dependency to verify API key
    
    Automatically loads database session if available for database-based key validation
    """
    # Try to get database session
    try:
        from app.db.database import get_db
        db_gen = get_db()
        db = next(db_gen)
        try:
            return auth_manager.validate_api_key(api_key, db)
        finally:
            db.close()
    except Exception as e:
        # Fallback to environment-based validation
        print(f"Database validation unavailable, using environment keys: {e}")
        return auth_manager.validate_api_key(api_key, None)
