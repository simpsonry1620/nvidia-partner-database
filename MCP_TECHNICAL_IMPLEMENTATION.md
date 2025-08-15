# MCP Technical Implementation Plan
## NVIDIA Partner Database - Detailed Code Examples

### 📋 **Overview**

This document provides detailed technical implementation code for adding MCP (Model Context Protocol) support to your existing NVIDIA Partner Database. The implementation leverages your current FastAPI structure and adds MCP tool wrappers around existing endpoints.

---

## 🏗️ **Project Structure**

```
app/
├── mcp/                          # New MCP implementation
│   ├── __init__.py
│   ├── server.py                 # MCP server implementation
│   ├── tools.py                  # Tool registry and definitions
│   ├── implementations.py        # Tool implementation wrappers
│   ├── schemas.py                # Schema translation layer
│   ├── auth.py                   # Authentication and security
│   └── utils.py                  # Utility functions
├── api/                          # Existing API endpoints
├── models/                       # Existing SQLAlchemy models
└── main.py                       # Updated with MCP integration
```

---

## 🔧 **Core MCP Server Implementation**

### **1. MCP Server Setup (`app/mcp/server.py`)**

```python
import asyncio
import json
from typing import Dict, Any, List
from mcp import Server, StdioServerParameters
from mcp.types import (
    CallToolRequest, CallToolResult, ListToolsRequest, ListToolsResult,
    Tool, ToolDescription, TextContent
)
from .tools import MCPToolRegistry
from .implementations import MCPToolImplementations
from .auth import MCPAuthManager

class NvidiaPartnerMCPServer:
    """
    MCP Server for NVIDIA Partner Database
    
    Provides standardized tool calling interface for AI agents
    to interact with partner and customer data.
    """
    
    def __init__(self):
        self.server = Server("nvidia-partner-db")
        self.tool_registry = MCPToolRegistry()
        self.tool_implementations = MCPToolImplementations()
        self.auth_manager = MCPAuthManager()
        self.register_handlers()
    
    def register_handlers(self):
        """Register MCP protocol handlers"""
        self.server.list_tools(self.list_tools)
        self.server.call_tool(self.call_tool)
        self.server.list_resources(self.list_resources)
        self.server.read_resource(self.read_resource)
    
    async def list_tools(self, request: ListToolsRequest) -> ListToolsResult:
        """List available tools for AI agents"""
        try:
            tools = []
            for tool_id, tool_def in self.tool_registry.get_tools().items():
                tool = Tool(
                    name=tool_def["name"],
                    description=tool_def["description"],
                    inputSchema=tool_def["inputSchema"]
                )
                tools.append(tool)
            
            return ListToolsResult(tools=tools)
        except Exception as e:
            # Log error and return empty list
            print(f"Error listing tools: {e}")
            return ListToolsResult(tools=[])
    
    async def call_tool(self, request: CallToolRequest) -> CallToolResult:
        """Execute a tool call from AI agent"""
        try:
            # Authenticate the request
            if not self.auth_manager.authenticate_request(request):
                return CallToolResult(
                    isError=True,
                    error=TextContent(
                        type="text",
                        text="Authentication failed"
                    )
                )
            
            # Get tool implementation
            tool_name = request.name
            tool_params = request.arguments
            
            if not hasattr(self.tool_implementations, tool_name):
                return CallToolResult(
                    isError=True,
                    error=TextContent(
                        type="text",
                        text=f"Tool '{tool_name}' not found"
                    )
                )
            
            # Execute tool
            method = getattr(self.tool_implementations, tool_name)
            result = await method(tool_params)
            
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            )
            
        except Exception as e:
            return CallToolResult(
                isError=True,
                error=TextContent(
                    type="text",
                    text=f"Tool execution error: {str(e)}"
                )
            )
    
    async def list_resources(self, request) -> ListResourcesResult:
        """List available data resources"""
        # For now, return basic resource list
        resources = [
            Resource(
                uri="nvidia://partners",
                name="NVIDIA Partners",
                description="Complete partner database with competencies and metrics",
                mimeType="application/json"
            ),
            Resource(
                uri="nvidia://customers", 
                name="NVIDIA Customers",
                description="Customer database with industry classification and hierarchy",
                mimeType="application/json"
            )
        ]
        return ListResourcesResult(resources=resources)
    
    async def read_resource(self, request) -> ReadResourceResult:
        """Read specific data resources"""
        # Implementation for reading specific data resources
        pass

    def run_stdio(self):
        """Run MCP server over stdio (for CLI integration)"""
        params = StdioServerParameters()
        asyncio.run(self.server.run(params))
    
    def run_http(self):
        """Run MCP server over HTTP (for web integration)"""
        # HTTP server implementation
        pass
```

---

## 🛠️ **Tool Registry and Definitions**

### **2. Tool Registry (`app/mcp/tools.py`)**

```python
from typing import Dict, Any
from app.models.enums import (
    PartnerType, PartnerTier, CustomerType, CompanySize, Industry
)

class MCPToolRegistry:
    """
    Registry of all available MCP tools
    
    Defines tool schemas, descriptions, and metadata for AI agents
    """
    
    def __init__(self):
        self.tools = self._initialize_tools()
    
    def _initialize_tools(self) -> Dict[str, Dict[str, Any]]:
        """Initialize all available tools with schemas"""
        return {
            # Partner Management Tools
            "get_partners": {
                "name": "get_partners",
                "description": "Retrieve NVIDIA partners with filtering and pagination options. Supports filtering by partner type, tier, industry, and competencies.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_type": {
                            "type": "string",
                            "enum": [pt.value for pt in PartnerType],
                            "description": "Filter by partner type (SP, OEM, ISV, etc.)"
                        },
                        "partner_tier": {
                            "type": "string", 
                            "enum": [pt.value for pt in PartnerTier],
                            "description": "Filter by partner tier (Elite, Preferred, Partner)"
                        },
                        "industry": {
                            "type": "string",
                            "description": "Filter by primary industry focus"
                        },
                        "competency": {
                            "type": "string",
                            "description": "Filter by specific competency area"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000,
                            "description": "Maximum number of partners to return"
                        },
                        "offset": {
                            "type": "integer",
                            "default": 0,
                            "minimum": 0,
                            "description": "Number of partners to skip for pagination"
                        }
                    },
                    "required": []
                }
            },
            
            "create_partner": {
                "name": "create_partner",
                "description": "Create a new NVIDIA partner with required and optional fields",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "name": {
                            "type": "string",
                            "description": "Partner contact name (required)"
                        },
                        "company_name": {
                            "type": "string", 
                            "description": "Company name (required)"
                        },
                        "email": {
                            "type": "string",
                            "format": "email",
                            "description": "Unique email address (required)"
                        },
                        "partner_type": {
                            "type": "string",
                            "enum": [pt.value for pt in PartnerType],
                            "description": "Partner type classification"
                        },
                        "partner_tier": {
                            "type": "string",
                            "enum": [pt.value for pt in PartnerTier],
                            "description": "Partner tier classification"
                        },
                        "specializations": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Technology specializations"
                        }
                    },
                    "required": ["name", "company_name", "email"]
                }
            },
            
            # Customer Management Tools
            "get_customers": {
                "name": "get_customers",
                "description": "Retrieve customers with industry classification, hierarchy filtering, and business metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_type": {
                            "type": "string",
                            "enum": [ct.value for ct in CustomerType],
                            "description": "Filter by customer type"
                        },
                        "industry": {
                            "type": "string",
                            "enum": [i.value for i in Industry],
                            "description": "Filter by primary industry"
                        },
                        "hierarchy_level": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 3,
                            "description": "Filter by hierarchy depth (0=root, 1=child, etc.)"
                        },
                        "parent_customer_id": {
                            "type": "integer",
                            "description": "Filter by parent customer ID"
                        },
                        "company_size": {
                            "type": "string",
                            "enum": [cs.value for cs in CompanySize],
                            "description": "Filter by company size category"
                        },
                        "limit": {
                            "type": "integer",
                            "default": 100,
                            "minimum": 1,
                            "maximum": 1000
                        },
                        "offset": {
                            "type": "integer",
                            "default": 0,
                            "minimum": 0
                        }
                    }
                }
            },
            
            # Analytics and Reporting Tools
            "get_industry_analysis": {
                "name": "get_industry_analysis",
                "description": "Analyze partner and customer distribution across industries with metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "analysis_type": {
                            "type": "string",
                            "enum": ["partners", "customers", "both"],
                            "default": "both",
                            "description": "Type of analysis to perform"
                        },
                        "include_metrics": {
                            "type": "boolean",
                            "default": True,
                            "description": "Include revenue and growth metrics"
                        },
                        "hierarchy_level": {
                            "type": "integer",
                            "minimum": 0,
                            "maximum": 3,
                            "description": "Industry hierarchy level for analysis"
                        }
                    }
                }
            },
            
            "get_competency_analysis": {
                "name": "get_competency_analysis",
                "description": "Analyze partner competency levels across NVIDIA technology areas",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "competency_id": {
                            "type": "integer",
                            "description": "Specific competency to analyze (optional)"
                        },
                        "partner_type": {
                            "type": "string",
                            "enum": [pt.value for pt in PartnerType],
                            "description": "Filter by partner type"
                        },
                        "include_partners": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include individual partner details"
                        }
                    }
                }
            },
            
            # Search and Discovery Tools
            "search_similar_partners": {
                "name": "search_similar_partners",
                "description": "Find partners similar to a given partner based on competencies, industries, and metrics",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "partner_id": {
                            "type": "integer",
                            "description": "Partner ID to find similar partners for"
                        },
                        "similarity_threshold": {
                            "type": "number",
                            "minimum": 0.0,
                            "maximum": 1.0,
                            "default": 0.7,
                            "description": "Minimum similarity score (0-1)"
                        },
                        "max_results": {
                            "type": "integer",
                            "default": 10,
                            "minimum": 1,
                            "maximum": 50
                        }
                    },
                    "required": ["partner_id"]
                }
            },
            
            "get_customer_hierarchy": {
                "name": "get_customer_hierarchy",
                "description": "Retrieve complete customer hierarchy tree for a given customer",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "customer_id": {
                            "type": "integer",
                            "description": "Customer ID to get hierarchy for"
                        },
                        "max_depth": {
                            "type": "integer",
                            "default": 3,
                            "minimum": 1,
                            "maximum": 5,
                            "description": "Maximum hierarchy depth to return"
                        },
                        "include_metrics": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include business metrics for each customer"
                        }
                    },
                    "required": ["customer_id"]
                }
            }
        }
    
    def get_tools(self) -> Dict[str, Dict[str, Any]]:
        """Get all registered tools"""
        return self.tools
    
    def get_tool(self, tool_name: str) -> Dict[str, Any]:
        """Get specific tool definition"""
        return self.tools.get(tool_name, {})
    
    def add_tool(self, tool_name: str, tool_def: Dict[str, Any]):
        """Add a new tool to the registry"""
        self.tools[tool_name] = tool_def
```

---

## 🔄 **Tool Implementation Wrappers**

### **3. Tool Implementations (`app/mcp/implementations.py`)**

```python
import asyncio
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.api import partners, customers, account_managers
from app.models.enums import PartnerType, PartnerTier, CustomerType, Industry
from .utils import MCPResponseFormatter, MCPErrorHandler

class MCPToolImplementations:
    """
    Implementation of all MCP tools
    
    Wraps existing FastAPI endpoint logic with MCP-compatible interfaces
    """
    
    def __init__(self):
        self.formatter = MCPResponseFormatter()
        self.error_handler = MCPErrorHandler()
    
    async def get_partners(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for partner retrieval"""
        try:
            # Extract and validate parameters
            partner_type = params.get("partner_type")
            partner_tier = params.get("partner_tier")
            industry = params.get("industry")
            competency = params.get("competency")
            limit = params.get("limit", 100)
            offset = params.get("offset", 0)
            
            # Get database session
            db = next(get_db())
            
            # Build query parameters
            query_params = {
                "skip": offset,
                "limit": limit
            }
            
            if partner_type:
                query_params["partner_type"] = PartnerType(partner_type)
            if partner_tier:
                query_params["partner_tier"] = PartnerTier(partner_tier)
            
            # Call existing business logic
            partners_data = await partners.get_partners(
                db=db,
                skip=query_params["skip"],
                limit=query_params["limit"],
                partner_type=query_params.get("partner_type"),
                partner_tier=query_params.get("partner_tier")
            )
            
            # Format response for MCP
            return self.formatter.format_partners_response(partners_data)
            
        except Exception as e:
            return self.error_handler.handle_error("get_partners", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def create_partner(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for partner creation"""
        try:
            # Validate required fields
            required_fields = ["name", "company_name", "email"]
            for field in required_fields:
                if field not in params:
                    raise ValueError(f"Required field '{field}' is missing")
            
            # Get database session
            db = next(get_db())
            
            # Create partner data structure
            partner_data = {
                "name": params["name"],
                "company_name": params["company_name"],
                "email": params["email"],
                "partner_type": PartnerType(params["partner_type"]) if params.get("partner_type") else None,
                "partner_tier": PartnerTier(params["partner_tier"]) if params.get("partner_tier") else None,
                "specializations": params.get("specializations", [])
            }
            
            # Call existing business logic
            created_partner = await partners.create_partner(db=db, partner=partner_data)
            
            return self.formatter.format_creation_response(created_partner, "partner")
            
        except Exception as e:
            return self.error_handler.handle_error("create_partner", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def get_customers(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for customer retrieval"""
        try:
            # Extract parameters
            customer_type = params.get("customer_type")
            industry = params.get("industry")
            hierarchy_level = params.get("hierarchy_level")
            parent_customer_id = params.get("parent_customer_id")
            company_size = params.get("company_size")
            limit = params.get("limit", 100)
            offset = params.get("offset", 0)
            
            # Get database session
            db = next(get_db())
            
            # Build query parameters
            query_params = {
                "skip": offset,
                "limit": limit
            }
            
            if customer_type:
                query_params["customer_type"] = CustomerType(customer_type)
            if industry:
                query_params["industry"] = Industry(industry)
            if hierarchy_level is not None:
                query_params["hierarchy_level"] = hierarchy_level
            if parent_customer_id:
                query_params["parent_customer_id"] = parent_customer_id
            
            # Call existing business logic
            customers_data = await customers.get_customers(
                db=db,
                skip=query_params["skip"],
                limit=query_params["limit"],
                customer_type=query_params.get("customer_type"),
                industry=query_params.get("industry"),
                hierarchy_level=query_params.get("hierarchy_level"),
                parent_customer_id=query_params.get("parent_customer_id")
            )
            
            return self.formatter.format_customers_response(customers_data)
            
        except Exception as e:
            return self.error_handler.handle_error("get_customers", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def get_industry_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze partner and customer distribution across industries"""
        try:
            analysis_type = params.get("analysis_type", "both")
            include_metrics = params.get("include_metrics", True)
            hierarchy_level = params.get("hierarchy_level", 0)
            
            db = next(get_db())
            
            # Perform industry analysis
            analysis_result = await self._perform_industry_analysis(
                db, analysis_type, include_metrics, hierarchy_level
            )
            
            return self.formatter.format_analysis_response(analysis_result)
            
        except Exception as e:
            return self.error_handler.handle_error("get_industry_analysis", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def get_competency_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze partner competency levels"""
        try:
            competency_id = params.get("competency_id")
            partner_type = params.get("partner_type")
            include_partners = params.get("include_partners", False)
            
            db = next(get_db())
            
            # Perform competency analysis
            analysis_result = await self._perform_competency_analysis(
                db, competency_id, partner_type, include_partners
            )
            
            return self.formatter.format_competency_analysis(analysis_result)
            
        except Exception as e:
            return self.error_handler.handle_error("get_competency_analysis", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def search_similar_partners(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Find similar partners using vector similarity"""
        try:
            partner_id = params["partner_id"]
            similarity_threshold = params.get("similarity_threshold", 0.7)
            max_results = params.get("max_results", 10)
            
            db = next(get_db())
            
            # Perform similarity search
            similar_partners = await self._find_similar_partners(
                db, partner_id, similarity_threshold, max_results
            )
            
            return self.formatter.format_similarity_response(similar_partners)
            
        except Exception as e:
            return self.error_handler.handle_error("search_similar_partners", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    async def get_customer_hierarchy(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get complete customer hierarchy tree"""
        try:
            customer_id = params["customer_id"]
            max_depth = params.get("max_depth", 3)
            include_metrics = params.get("include_metrics", False)
            
            db = next(get_db())
            
            # Get hierarchy tree
            hierarchy_tree = await self._get_customer_hierarchy_tree(
                db, customer_id, max_depth, include_metrics
            )
            
            return self.formatter.format_hierarchy_response(hierarchy_tree)
            
        except Exception as e:
            return self.error_handler.handle_error("get_customer_hierarchy", str(e))
        finally:
            if 'db' in locals():
                db.close()
    
    # Private helper methods
    async def _perform_industry_analysis(self, db: Session, analysis_type: str, 
                                       include_metrics: bool, hierarchy_level: int) -> Dict[str, Any]:
        """Perform industry analysis using existing business logic"""
        # Implementation would call your existing analytics endpoints
        pass
    
    async def _perform_competency_analysis(self, db: Session, competency_id: Optional[int],
                                         partner_type: Optional[str], include_partners: bool) -> Dict[str, Any]:
        """Perform competency analysis"""
        # Implementation would call your existing competency endpoints
        pass
    
    async def _find_similar_partners(self, db: Session, partner_id: int,
                                   similarity_threshold: float, max_results: int) -> List[Dict[str, Any]]:
        """Find similar partners using vector similarity"""
        # Implementation would use your pgvector setup
        pass
    
    async def _get_customer_hierarchy_tree(self, db: Session, customer_id: int,
                                         max_depth: int, include_metrics: bool) -> Dict[str, Any]:
        """Get customer hierarchy tree"""
        # Implementation would use your existing hierarchy logic
        pass
```

---

## 🔐 **Authentication and Security**

### **4. Authentication Manager (`app/mcp/auth.py`)**

```python
import hashlib
import time
from typing import Dict, Any, Optional
from app.core.config import settings

class MCPAuthManager:
    """
    Authentication and authorization for MCP requests
    
    Manages API keys, rate limiting, and access control
    """
    
    def __init__(self):
        self.api_keys = self._load_api_keys()
        self.rate_limits = {}  # Track request rates per key
        self.max_requests_per_minute = 100
    
    def _load_api_keys(self) -> Dict[str, Dict[str, Any]]:
        """Load API keys from configuration"""
        # In production, load from secure storage
        return {
            "demo_key": {
                "key": "demo_key_12345",
                "permissions": ["read", "write"],
                "rate_limit": 100,
                "expires_at": None
            }
        }
    
    def authenticate_request(self, request) -> bool:
        """Authenticate MCP request"""
        try:
            # Extract API key from request headers or metadata
            api_key = self._extract_api_key(request)
            if not api_key:
                return False
            
            # Validate API key
            if not self._validate_api_key(api_key):
                return False
            
            # Check rate limiting
            if not self._check_rate_limit(api_key):
                return False
            
            return True
            
        except Exception as e:
            print(f"Authentication error: {e}")
            return False
    
    def _extract_api_key(self, request) -> Optional[str]:
        """Extract API key from request"""
        # Implementation depends on how MCP requests include auth
        # Could be in headers, metadata, or request context
        return getattr(request, 'metadata', {}).get('api_key')
    
    def _validate_api_key(self, api_key: str) -> bool:
        """Validate API key exists and is active"""
        if api_key not in self.api_keys:
            return False
        
        key_info = self.api_keys[api_key]
        
        # Check expiration
        if key_info.get("expires_at") and time.time() > key_info["expires_at"]:
            return False
        
        return True
    
    def _check_rate_limit(self, api_key: str) -> bool:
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
        
        # Check if under limit
        if len(self.rate_limits[api_key]) >= self.max_requests_per_minute:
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
```

---

## 📊 **Response Formatting and Error Handling**

### **5. Response Formatter (`app/mcp/utils.py`)**

```python
from typing import Dict, Any, List, Union
from datetime import datetime
import json

class MCPResponseFormatter:
    """
    Format responses for MCP compatibility
    
    Converts internal data structures to MCP-standard formats
    """
    
    def format_partners_response(self, partners_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format partners response for MCP"""
        return {
            "success": True,
            "data": {
                "partners": partners_data,
                "count": len(partners_data),
                "timestamp": datetime.utcnow().isoformat()
            },
            "metadata": {
                "source": "nvidia_partner_database",
                "version": "1.0.0"
            }
        }
    
    def format_customers_response(self, customers_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format customers response for MCP"""
        return {
            "success": True,
            "data": {
                "customers": customers_data,
                "count": len(customers_data),
                "timestamp": datetime.utcnow().isoformat()
            },
            "metadata": {
                "source": "nvidia_partner_database",
                "version": "1.0.0"
            }
        }
    
    def format_creation_response(self, created_entity: Dict[str, Any], entity_type: str) -> Dict[str, Any]:
        """Format entity creation response"""
        return {
            "success": True,
            "data": {
                "entity": created_entity,
                "entity_type": entity_type,
                "created_at": datetime.utcnow().isoformat()
            },
            "message": f"{entity_type.title()} created successfully"
        }
    
    def format_analysis_response(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format analysis response"""
        return {
            "success": True,
            "data": analysis_data,
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_type": "industry_distribution"
        }
    
    def format_competency_analysis(self, analysis_data: Dict[str, Any]) -> Dict[str, Any]:
        """Format competency analysis response"""
        return {
            "success": True,
            "data": analysis_data,
            "timestamp": datetime.utcnow().isoformat(),
            "analysis_type": "competency_levels"
        }
    
    def format_similarity_response(self, similar_partners: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Format similarity search response"""
        return {
            "success": True,
            "data": {
                "similar_partners": similar_partners,
                "count": len(similar_partners),
                "search_method": "vector_similarity"
            },
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def format_hierarchy_response(self, hierarchy_tree: Dict[str, Any]) -> Dict[str, Any]:
        """Format customer hierarchy response"""
        return {
            "success": True,
            "data": hierarchy_tree,
            "timestamp": datetime.utcnow().isoformat(),
            "structure_type": "hierarchical_tree"
        }

class MCPErrorHandler:
    """Handle and format errors for MCP responses"""
    
    def handle_error(self, tool_name: str, error_message: str) -> Dict[str, Any]:
        """Format error response for MCP"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": error_message,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "execution_error"
            }
        }
    
    def handle_validation_error(self, tool_name: str, field_errors: List[str]) -> Dict[str, Any]:
        """Format validation error response"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": "Validation failed",
                "field_errors": field_errors,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "validation_error"
            }
        }
    
    def handle_auth_error(self, tool_name: str, reason: str) -> Dict[str, Any]:
        """Format authentication error response"""
        return {
            "success": False,
            "error": {
                "tool": tool_name,
                "message": "Authentication failed",
                "reason": reason,
                "timestamp": datetime.utcnow().isoformat(),
                "error_type": "authentication_error"
            }
        }
```

---

## 🔗 **Integration with Existing FastAPI App**

### **6. Updated Main Application (`app/main.py`)**

```python
# Add to existing imports
from app.mcp.server import NvidiaPartnerMCPServer

# Initialize MCP server alongside FastAPI
mcp_server = NvidiaPartnerMCPServer()

# Add MCP endpoint for HTTP-based access (optional)
@app.post("/mcp/tools")
async def mcp_tools_endpoint(request: dict):
    """MCP tools endpoint for AI agent interaction"""
    return await mcp_server.handle_request(request)

@app.get("/mcp/health")
async def mcp_health_check():
    """MCP server health check"""
    return {
        "status": "healthy",
        "service": "nvidia-partner-mcp",
        "version": "1.0.0",
        "tools_available": len(mcp_server.tool_registry.get_tools())
    }
```

---

## 🚀 **Deployment and Testing**

### **7. Docker Configuration Updates**

```dockerfile
# Add to Dockerfile
RUN pip install mcp-server-sdk mcp-types

# Copy MCP implementation
COPY app/mcp/ /app/app/mcp/
```

### **8. Testing MCP Integration**

```python
# test_mcp_integration.py
import asyncio
from app.mcp.server import NvidiaPartnerMCPServer

async def test_mcp_tools():
    """Test MCP tool functionality"""
    server = NvidiaPartnerMCPServer()
    
    # Test tool listing
    tools = await server.list_tools(None)
    print(f"Available tools: {len(tools.tools)}")
    
    # Test partner retrieval
    result = await server.call_tool({
        "name": "get_partners",
        "arguments": {"limit": 5}
    })
    print(f"Tool result: {result}")

if __name__ == "__main__":
    asyncio.run(test_mcp_tools())
```

---

## 📋 **Implementation Checklist**

### **Phase 1: Foundation (Week 1-2)**
- [ ] Install MCP dependencies
- [ ] Create MCP directory structure
- [ ] Implement basic MCP server
- [ ] Create tool registry
- [ ] Implement 2-3 basic tools (GET operations)

### **Phase 2: Core Functionality (Week 3-4)**
- [ ] Implement all CRUD tools
- [ ] Add authentication and rate limiting
- [ ] Implement error handling
- [ ] Add response formatting
- [ ] Test with basic AI agent queries

### **Phase 3: Advanced Features (Week 5-6)**
- [ ] Implement analytics tools
- [ ] Add vector similarity search
- [ ] Implement hierarchy tools
- [ ] Add comprehensive error handling
- [ ] Performance testing and optimization

### **Phase 4: Production Ready (Week 7-8)**
- [ ] Security hardening
- [ ] Load testing
- [ ] Documentation
- [ ] Deployment automation
- [ ] Monitoring and logging

---

## 🎯 **Next Steps**

1. **Review MCP specification** and understand tool requirements
2. **Start with Phase 1** - basic MCP server and 2-3 tools
3. **Test with AI agents** to validate usability
4. **Iterate and expand** based on feedback and requirements
5. **Plan production deployment** with proper security and monitoring

This implementation provides a solid foundation for AI agent interaction with your NVIDIA Partner Database while maintaining compatibility with your existing FastAPI structure.
