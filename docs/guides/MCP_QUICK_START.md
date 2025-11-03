# MCP Quick Start Guide
## Get Started with NVIDIA Partner Database MCP Server

### 🚀 **Quick Start (5 Minutes)**

#### **1. Start the Server**
```bash
cd /home/ryan/projects/partner_db
docker compose up --build
```

Wait for: `"Starting NVIDIA Partner Database Server..."`

#### **2. Verify MCP is Running**
```bash
# Check MCP health
curl http://localhost:8000/mcp/health

# Expected response:
# {
#   "status": "healthy",
#   "service": "nvidia-partner-mcp",
#   "version": "1.0.0",
#   "tools_available": 14,
#   "ready": true
# }
```

#### **3. List Available Tools**
```bash
curl http://localhost:8000/mcp/tools
```

You should see 14 tools including:
- `get_partners`
- `get_customers`
- `get_customer_hierarchy`
- `get_industry_analysis`
- And 10 more...

#### **4. Call Your First Tool**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_partners",
    "arguments": {
      "limit": 5
    }
  }'
```

---

### 📖 **Common Tool Examples**

#### **Get Partners by Type**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_partners",
    "arguments": {
      "partner_type": "SP",
      "partner_tier": "Elite",
      "limit": 10
    }
  }'
```

#### **Get Customers by Hierarchy Level**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_customers",
    "arguments": {
      "hierarchy_level": 0,
      "limit": 10
    }
  }'
```

#### **Get Customer Hierarchy Tree**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_customer_hierarchy",
    "arguments": {
      "customer_id": 1,
      "max_depth": 3,
      "include_metrics": true
    }
  }'
```

#### **Get Partner Statistics**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_partner_statistics",
    "arguments": {
      "group_by": "all"
    }
  }'
```

#### **Get Industry Analysis**
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_industry_analysis",
    "arguments": {
      "analysis_type": "both",
      "include_metrics": true
    }
  }'
```

---

### 🧪 **Run Tests**

```bash
# Run the MCP integration test suite
python test_mcp_integration.py
```

Expected output:
```
✓ MCP Server initialized successfully
✓ Server info retrieved successfully
✓ Health check passed
✓ Listed 14 tools successfully
✓ All core MCP server tests passed!
```

---

### 🌐 **Web Interface**

Open in your browser:

- **API Documentation**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **MCP Info**: http://localhost:8000/mcp/info
- **MCP Tools**: http://localhost:8000/mcp/tools

---

### 🔍 **Tool Discovery**

#### **Get Tool Information**
```bash
curl http://localhost:8000/mcp/tools/get_partners
```

This returns:
- Tool description
- Input schema with all parameters
- Required vs optional fields
- Parameter types and constraints

---

### 📊 **All Available Tools**

1. **Partner Management**
   - `get_partners` - List partners with filtering
   - `get_partner_by_id` - Get specific partner
   - `get_partner_statistics` - Partner analytics

2. **Customer Management**
   - `get_customers` - List customers with filtering
   - `get_customer_by_id` - Get specific customer
   - `get_customer_hierarchy` - Get hierarchy tree
   - `get_customer_statistics` - Customer analytics

3. **Analytics**
   - `get_industry_analysis` - Industry distribution
   - `get_partner_statistics` - Partner metrics
   - `get_customer_statistics` - Customer metrics

4. **Account Management**
   - `get_account_managers` - List account managers

5. **GenAI Scorecards**
   - `get_genai_scorecards` - AI readiness scores

6. **Event Tracking**
   - `get_events` - List events
   - `get_event_attendance` - Event participation

---

### 🐛 **Troubleshooting**

#### **Server Won't Start**
```bash
# Check if port 8000 is in use
lsof -i :8000

# Stop existing containers
docker compose down

# Rebuild and start
docker compose up --build
```

#### **MCP Endpoints Return 404**
```bash
# Verify MCP server is initialized
curl http://localhost:8000/mcp/health

# Check logs
docker logs nvidia-partner-app
```

#### **Tool Returns Error**
- Check tool parameters match the schema
- Verify database has data
- Check tool-specific requirements (e.g., customer_id exists)

---

### 📝 **Next Steps**

1. **Explore All Tools**: Try each of the 14 tools
2. **Test with Your Data**: Use real partner/customer IDs
3. **Integrate with AI**: Connect Claude or GPT to the MCP endpoints
4. **Build Custom Tools**: Add new tools in `app/mcp/tools.py`

---

### 📚 **Documentation**

- **MCP Server Tools**: See [MCP Server Tools Documentation](../features/MCP_SERVER_TOOLS_DOCUMENTATION.md)
- **MCP Package Technical Guide**: See [app/mcp/README.md](../../app/mcp/README.md)
- **Tool Reference**: [MCP Tools Quick Reference](MCP_TOOLS_QUICK_REFERENCE.md)
- **Test Suite**: `test_mcp_integration.py` (project root)

---

### ✅ **You're Ready!**

Your MCP server is now running and ready to:
- ✅ Serve 14 tools to AI agents
- ✅ Handle partner and customer queries
- ✅ Provide analytics and insights
- ✅ Support AI-powered applications

**Happy building! 🚀**

