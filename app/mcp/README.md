# MCP (Model Context Protocol) Package
## NVIDIA Partner Database - AI Agent Integration

This package provides MCP server functionality for the NVIDIA Partner Database, enabling AI agents to interact with partner and customer data through standardized tool calling interfaces.

---

## 📁 **Package Structure**

```
app/mcp/
├── __init__.py              # Package initialization and exports
├── server.py                # MCP server core implementation
├── tools.py                 # Tool registry with 14 tool definitions
├── implementations.py       # Tool implementation wrappers
├── auth.py                  # Authentication and rate limiting
├── utils.py                 # Response formatters and error handlers
└── README.md               # This file
```

---

## 🔧 **Components**

### **1. server.py - MCP Server Core**

**Class:** `NvidiaPartnerMCPServer`

Main server class that handles:
- Tool listing and discovery
- Tool execution with parameter validation
- Error handling and response formatting
- Request routing and method handling

**Key Methods:**
- `list_tools()` - List all available tools
- `call_tool(name, arguments)` - Execute a specific tool
- `get_tool_info(name)` - Get tool schema and description
- `handle_request(request)` - Generic request handler
- `get_server_info()` - Server metadata
- `get_health_status()` - Health check

### **2. tools.py - Tool Registry**

**Class:** `MCPToolRegistry`

Centralized registry of all MCP tools with JSON Schema definitions.

**Features:**
- 14 tool definitions with complete schemas
- Parameter validation via JSON Schema
- Enum-based type constraints
- Rich tool descriptions for AI agents

**Tool Categories:**
- Partner Management (3 tools)
- Customer Management (4 tools)
- Analytics & Reporting (3 tools)
- Account Management (1 tool)
- GenAI Scorecards (1 tool)
- Event Tracking (2 tools)

### **3. implementations.py - Tool Implementations**

**Class:** `MCPToolImplementations`

Wraps existing FastAPI endpoint logic with MCP-compatible interfaces.

**Features:**
- Database query execution via SQLAlchemy
- Raw SQL for enum validation bypass
- Response formatting for MCP compatibility
- Error handling and validation
- Helper methods for object-to-dict conversion

**Key Methods:**
- `get_partners()` - Partner retrieval
- `get_customers()` - Customer retrieval
- `get_customer_hierarchy()` - Hierarchy tree
- `get_industry_analysis()` - Industry analytics
- `get_partner_statistics()` - Partner metrics
- And 9 more tool implementations...

### **4. auth.py - Authentication Manager**

**Class:** `MCPAuthManager`

Handles authentication and rate limiting for MCP requests.

**Features:**
- API key-based authentication
- Rate limiting (100 requests/minute default)
- Permission-based access control
- Key expiration support
- Automatic cleanup of old rate limit entries

**Key Methods:**
- `authenticate_request()` - Validate request
- `_validate_api_key()` - Check API key validity
- `_check_rate_limit()` - Enforce rate limits
- `get_permissions()` - Get key permissions
- `has_permission()` - Check specific permission

### **5. utils.py - Utilities**

**Classes:**
- `MCPResponseFormatter` - Standardized response formatting
- `MCPErrorHandler` - Consistent error handling

**Features:**
- Timestamp inclusion in all responses
- Metadata attachment (source, version)
- Error categorization (execution, validation, auth)
- Consistent JSON structure

---

## 🚀 **Usage**

### **Initialize MCP Server**

```python
from app.mcp.server import NvidiaPartnerMCPServer

# Create server instance
mcp_server = NvidiaPartnerMCPServer()

# Get server info
info = mcp_server.get_server_info()

# List available tools
tools = await mcp_server.list_tools()

# Call a tool
result = await mcp_server.call_tool("get_partners", {
    "partner_type": "SP",
    "limit": 10
})
```

### **Add a New Tool**

1. **Define in tools.py:**
```python
"my_new_tool": {
    "name": "my_new_tool",
    "description": "Description of what the tool does",
    "inputSchema": {
        "type": "object",
        "properties": {
            "param1": {
                "type": "string",
                "description": "Parameter description"
            }
        },
        "required": ["param1"]
    }
}
```

2. **Implement in implementations.py:**
```python
async def my_new_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
    """Implementation of my_new_tool"""
    db = None
    try:
        param1 = params.get("param1")
        db = next(get_db())
        
        # Your implementation here
        result = ...
        
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        return self.error_handler.handle_error("my_new_tool", str(e))
    finally:
        if db:
            db.close()
```

3. **Test:**
```python
result = await server.call_tool("my_new_tool", {"param1": "value"})
```

---

## 🔒 **Security**

### **Authentication**

API keys are configured in `auth.py`:
```python
self.api_keys = {
    "your_api_key": {
        "key": "your_api_key",
        "permissions": ["read", "write"],
        "rate_limit": 100,
        "expires_at": None
    }
}
```

**Production:** Load keys from environment variables or secrets manager.

### **Rate Limiting**

Default: 100 requests per minute per API key

Configure in `auth.py`:
```python
self.max_requests_per_minute = 100
```

---

## 🧪 **Testing**

Run the test suite from project root:
```bash
python test_mcp_integration.py
```

Test individual tools:
```python
from app.mcp.server import NvidiaPartnerMCPServer

server = NvidiaPartnerMCPServer()
result = await server.call_tool("get_partners", {"limit": 5})
print(result)
```

---

## 📊 **Response Format**

### **Success Response**
```json
{
  "success": true,
  "data": {
    "partners": [...],
    "count": 10,
    "timestamp": "2025-10-21T12:00:00Z"
  },
  "metadata": {
    "source": "nvidia_partner_database",
    "version": "1.0.0"
  }
}
```

### **Error Response**
```json
{
  "success": false,
  "error": {
    "tool": "get_partners",
    "message": "Error description",
    "timestamp": "2025-10-21T12:00:00Z",
    "error_type": "execution_error"
  }
}
```

---

## 🛠️ **Maintenance**

### **Adding Tools**
1. Define schema in `tools.py`
2. Implement in `implementations.py`
3. Test with `test_mcp_integration.py`

### **Updating Tools**
1. Modify schema in `tools.py`
2. Update implementation in `implementations.py`
3. Update tests if needed

### **Debugging**
- Check server logs: `docker logs nvidia-partner-app`
- Test tool directly: `python test_mcp_integration.py`
- Verify schema: `curl http://localhost:8000/mcp/tools/{tool_name}`

---

## 📚 **Documentation**

- **Quick Start:** [MCP Quick Start](../../docs/guides/MCP_QUICK_START.md)
- **Tools Reference:** [MCP Tools Quick Reference](../../docs/guides/MCP_TOOLS_QUICK_REFERENCE.md)
- **Server Tools Guide:** [MCP Server Tools Documentation](../../docs/features/MCP_SERVER_TOOLS_DOCUMENTATION.md)
- **Test Suite:** [test_mcp_integration.py](../../test_mcp_integration.py)

---

## 🔗 **Integration**

The MCP server is integrated with FastAPI in `app/main.py`:

```python
from app.mcp.server import NvidiaPartnerMCPServer

# Initialize
mcp_server = NvidiaPartnerMCPServer()

# Endpoints
@app.get("/mcp/tools")
async def mcp_list_tools():
    return await mcp_server.list_tools()

@app.post("/mcp/tools/call")
async def mcp_call_tool(request: dict):
    return await mcp_server.call_tool(
        request.get("name"),
        request.get("arguments", {})
    )
```

---

## 🎯 **Best Practices**

1. **Always close database connections** in tool implementations
2. **Use try-finally blocks** to ensure cleanup
3. **Validate parameters** before database queries
4. **Return consistent response format** using formatters
5. **Handle errors gracefully** with error handlers
6. **Document tool schemas** thoroughly for AI agents
7. **Test tools individually** before integration

---

## 📈 **Performance**

- **Database connections:** Managed per-request
- **Rate limiting:** In-memory tracking
- **Response caching:** Not implemented (add if needed)
- **Query optimization:** Uses existing optimized queries

---

## 🚦 **Status**

✅ **Production Ready**
- 14 tools implemented and tested
- Authentication framework in place
- Rate limiting configured
- Error handling comprehensive
- Documentation complete

---

## 📞 **Support**

For issues or questions:
1. Check documentation in project root
2. Review test suite examples
3. Consult FastAPI docs at `/docs`
4. Check MCP specification

---

**Version:** 1.0.0  
**Last Updated:** October 21, 2025  
**Status:** Complete and Ready

