from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from app.core.config import settings
from app.api import partners, customers_simple, account_managers, reports, subscriptions, industry_hierarchies, users, genai_scorecards, events, event_attendance, customer_aliases, mcp_keys
from app.api import nvidia_employees as nvidia_employees_api
from app.db.database import engine
from app.models import partner, customer, account_manager, report, subscription, account_manager_partner, account_manager_customer, industry_hierarchy, user, genai_scorecard, event, event_attendance as event_attendance_model, customer_alias, mcp_api_key
from app.models import nvidia_employee, nvidia_employee_assignment
from app.mcp.server import NvidiaPartnerMCPServer
from app.mcp.auth import verify_api_key, auth_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting NVIDIA Partner Database Server...")
    # Create database tables
    partner.Base.metadata.create_all(bind=engine)
    customer.Base.metadata.create_all(bind=engine)
    account_manager.Base.metadata.create_all(bind=engine)
    report.Base.metadata.create_all(bind=engine)
    subscription.Base.metadata.create_all(bind=engine)
    account_manager_partner.Base.metadata.create_all(bind=engine)
    account_manager_customer.Base.metadata.create_all(bind=engine)
    industry_hierarchy.Base.metadata.create_all(bind=engine)
    user.Base.metadata.create_all(bind=engine)
    genai_scorecard.Base.metadata.create_all(bind=engine)
    # New event tracking tables
    event.Base.metadata.create_all(bind=engine)
    event_attendance_model.Base.metadata.create_all(bind=engine)
    customer_alias.Base.metadata.create_all(bind=engine)
    mcp_api_key.Base.metadata.create_all(bind=engine)
    # Team-of-Four tables
    nvidia_employee.Base.metadata.create_all(bind=engine)
    nvidia_employee_assignment.Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")
    
    yield
    
    # Shutdown
    print("Shutting down NVIDIA Partner Database Server...")


app = FastAPI(
    title="NVIDIA Partner Database Server",
    description="A pgvector-powered database server for storing and searching NVIDIA partner and customer information",
    version="1.0.0",
    lifespan=lifespan
)

# Initialize MCP server
mcp_server = NvidiaPartnerMCPServer()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers
app.include_router(partners.router, prefix="/api/v1")
app.include_router(customers_simple.router, prefix="/api/v1")
app.include_router(account_managers.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(subscriptions.router, prefix="/api/v1")
app.include_router(industry_hierarchies.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(genai_scorecards.router, prefix="/api/v1")
app.include_router(events.router, prefix="/api/v1")
app.include_router(event_attendance.router, prefix="/api/v1")
app.include_router(customer_aliases.router, prefix="/api/v1")
app.include_router(mcp_keys.router, prefix="/api/v1")
app.include_router(nvidia_employees_api.router, prefix="/api/v1/nvidia-employees")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "NVIDIA Partner Database Server",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "nvidia-partner-db",
        "version": "1.0.0"
    }


# MCP Endpoints
@app.get("/mcp/info")
async def mcp_server_info():
    """Get MCP server information"""
    return mcp_server.get_server_info()


@app.get("/mcp/health")
async def mcp_health_check():
    """MCP server health check"""
    return mcp_server.get_health_status()


@app.get("/mcp/tools")
async def mcp_list_tools(api_key_info: dict = Depends(verify_api_key)):
    """List all available MCP tools (requires API key in production)"""
    return await mcp_server.list_tools()


@app.get("/mcp/tools/{tool_name}")
async def mcp_get_tool_info(tool_name: str, api_key_info: dict = Depends(verify_api_key)):
    """Get information about a specific MCP tool (requires API key in production)"""
    return await mcp_server.get_tool_info(tool_name)


@app.post("/mcp/tools/call")
async def mcp_call_tool(request: dict, api_key_info: dict = Depends(verify_api_key)):
    """
    Call an MCP tool (requires API key in production)
    
    Headers:
        X-API-Key: Your API key
    
    Request body:
    {
        "name": "tool_name",
        "arguments": {
            "param1": "value1",
            "param2": "value2"
        }
    }
    """
    tool_name = request.get("name")
    arguments = request.get("arguments", {})
    
    if not tool_name:
        return {
            "success": False,
            "error": {
                "type": "invalid_request",
                "message": "Tool name is required"
            }
        }
    
    # Check permissions for write operations
    if any(keyword in tool_name.lower() for keyword in ["create", "update", "delete", "write"]):
        if "write" not in api_key_info.get("permissions", []):
            return {
                "success": False,
                "error": {
                    "type": "permission_denied",
                    "message": "This tool requires 'write' permission"
                }
            }
    
    return await mcp_server.call_tool(tool_name, arguments)


@app.post("/mcp/request")
async def mcp_handle_request(request: dict, api_key_info: dict = Depends(verify_api_key)):
    """
    Handle generic MCP request (requires API key in production)
    
    Headers:
        X-API-Key: Your API key
    
    Request body:
    {
        "method": "tools/list" | "tools/call" | "tools/info",
        "params": {...}
    }
    """
    return await mcp_server.handle_request(request)


@app.get("/mcp/auth/status")
async def mcp_auth_status(api_key_info: dict = Depends(verify_api_key)):
    """
    Get authentication status and rate limit info
    
    Headers:
        X-API-Key: Your API key (optional in development mode)
    """
    if api_key_info.get("anonymous"):
        return {
            "authenticated": False,
            "mode": "development",
            "permissions": api_key_info.get("permissions", []),
            "rate_limit": {
                "requests_limit": 100,
                "note": "Set MCP_REQUIRE_AUTH=true to enforce authentication"
            },
            "message": "Running in development mode - API key not required"
        }
    
    rate_limit_status = auth_manager.get_rate_limit_status(api_key_info["key"])
    
    return {
        "authenticated": True,
        "api_key": api_key_info["key"][:8] + "..." if len(api_key_info["key"]) > 8 else api_key_info["key"],
        "permissions": api_key_info.get("permissions", []),
        "rate_limit": rate_limit_status
    }


@app.get("/test/customer/{customer_id}")
async def test_customer_hierarchy(customer_id: int):
    """Test endpoint to verify hierarchy fields work"""
    from app.db.database import get_db
    from sqlalchemy import text
    
    db = next(get_db())
    
    try:
        result = db.execute(text("""
            SELECT name, hierarchy_level, root_customer_id, 
                   level1_customer_id, level2_customer_id, level3_customer_id,
                   parent_customer_id
            FROM customers 
            WHERE id = :customer_id AND is_active = true
        """), {"customer_id": customer_id})
        
        row = result.first()
        if not row:
            return {"error": "Customer not found"}
        
        return {
            "name": row.name,
            "hierarchy_level": row.hierarchy_level,
            "root_customer_id": row.root_customer_id,
            "level1_customer_id": row.level1_customer_id,
            "level2_customer_id": row.level2_customer_id,
            "level3_customer_id": row.level3_customer_id,
            "parent_customer_id": row.parent_customer_id
        }
    except Exception as e:
        return {"error": str(e)}
    finally:
        db.close()


@app.get("/api/v1/customers/working/hierarchy-level-0")
async def get_customers_hierarchy_level_0_working():
    """Working endpoint for hierarchy_level=0 - completely bypasses enum validation"""
    
    try:
        from app.db.database import get_db
        from sqlalchemy import text
        
        db = next(get_db())
        
        # Query that only selects safe fields (no enum fields)
        sql = """
            SELECT 
                id, name, email, phone, address, city, state, country, website,
                sub_industry, revenue, employees,
                salesforce_url, govwin_url, usaspending_url,
                parent_customer_id, partner_referral, customer_since,
                hierarchy_level, root_customer_id, level1_customer_id, 
                level2_customer_id, level3_customer_id,
                created_at, updated_at, is_active
            FROM customers 
            WHERE hierarchy_level = 0 AND is_active = true
            ORDER BY id
            LIMIT 1000
        """
        
        # Use SQLAlchemy text() to execute query
        result = db.execute(text(sql))
        
        # Convert rows to list of dicts
        customers = []
        columns = None
        for row in result:
            if columns is None:
                columns = list(row._mapping.keys())
            customer_dict = dict(row._mapping)
            customers.append(customer_dict)
        
        db.close()
        
        if columns is None:
            columns = []
        
        return {
            "success": True,
            "customers": customers,
            "count": len(customers),
            "note": "This endpoint excludes customer_type, industry, and company_size fields to avoid enum validation issues",
            "fields_included": columns
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "note": "If this fails, use the direct database query provided in the documentation"
        }


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )
