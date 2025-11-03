# MCP API Key Management - Quick Reference Card

**Status:** ✅ Complete and Tested  
**Date:** October 21, 2025

---

## 🚀 Quick Start

### Create an API Key
```bash
curl -X POST http://localhost:8000/api/v1/mcp-keys/ \
  -H "Content-Type: application/json" \
  -d '{
    "key_name": "my-api-key",
    "description": "My integration key",
    "permissions": ["read", "write"],
    "rate_limit": 100
  }'
```

### Use the API Key
```bash
curl -H "X-API-Key: mcp_your_key_here" \
  http://localhost:8000/mcp/auth/status
```

---

## 📡 API Endpoints

**Base:** `/api/v1/mcp-keys`

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/` | Create key |
| GET | `/` | List keys |
| GET | `/{id}` | Get key |
| PUT | `/{id}` | Update key |
| DELETE | `/{id}` | Delete key |
| POST | `/{id}/rotate` | Rotate key |
| GET | `/{id}/stats` | Get stats |

---

## 🔑 Key Format

**Generated:** `mcp_<32_bytes_random>`  
**Example:** `mcp_6kzwA6e-eBEPdY2ofjs9ouf2SvjmYbsxZnuWaGQ3fa4`  
**Display:** `mcp_6kzwA6e-...` (first 12 chars)

---

## 🔐 Security

- **Storage:** SHA-256 hash only
- **Display:** One time during creation
- **Validation:** Hash comparison
- **Rate Limit:** Per-key configurable
- **Permissions:** read, write

---

## ⚙️ Configuration

```yaml
# docker-compose.yml
MCP_REQUIRE_AUTH: "false"        # Dev: false, Prod: true
MCP_USE_DATABASE_KEYS: "true"    # Use database keys
MCP_DEMO_KEY: "demo_key_12345"   # Fallback (dev only)
```

---

## 📋 Common Tasks

### List All Keys
```bash
curl http://localhost:8000/api/v1/mcp-keys/
```

### List Including Inactive
```bash
curl 'http://localhost:8000/api/v1/mcp-keys/?include_inactive=true'
```

### Update Key
```bash
curl -X PUT http://localhost:8000/api/v1/mcp-keys/1 \
  -H "Content-Type: application/json" \
  -d '{"rate_limit": 200}'
```

### Rotate Key
```bash
curl -X POST http://localhost:8000/api/v1/mcp-keys/1/rotate
```

### Deactivate Key
```bash
curl -X DELETE http://localhost:8000/api/v1/mcp-keys/1
```

### Hard Delete Key
```bash
curl -X DELETE 'http://localhost:8000/api/v1/mcp-keys/1?hard_delete=true'
```

---

## 🧪 Test MCP Integration

### Check Auth Status
```bash
curl -H "X-API-Key: mcp_your_key" \
  http://localhost:8000/mcp/auth/status
```

### List MCP Tools
```bash
curl -H "X-API-Key: mcp_your_key" \
  http://localhost:8000/mcp/tools
```

### Call MCP Tool
```bash
curl -X POST http://localhost:8000/mcp/tools/call \
  -H "X-API-Key: mcp_your_key" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "get_customer_statistics",
    "arguments": {"group_by": "all"}
  }'
```

---

## 📚 Documentation Files

1. **`FRONTEND_MCP_KEY_MANAGEMENT.md`** - Frontend guide (comprehensive)
2. **`MCP_KEY_MANAGEMENT_SUMMARY.md`** - Technical overview
3. **`MCP_KEY_MANAGEMENT_COMPLETE.md`** - Implementation status
4. **`FRONTEND_TEAM_MESSAGE.md`** - Team communication
5. **`MCP_KEY_QUICK_REFERENCE.md`** - This file

---

## 🐛 Troubleshooting

### "Invalid or expired API key"
- Check key is active: `GET /api/v1/mcp-keys/`
- Verify key copied correctly (no spaces)
- Check key hasn't expired

### "Rate limit exceeded"
- Check key's rate_limit: `GET /api/v1/mcp-keys/{id}`
- Wait 60 seconds for reset
- Increase limit: `PUT /api/v1/mcp-keys/{id}`

### Keys not loading from database
- Check `MCP_USE_DATABASE_KEYS=true`
- Verify database connection
- Check table exists: `\dt mcp_api_keys`
- Review logs: `docker logs nvidia-partner-app`

---

## 📞 Quick Links

- **API Docs:** http://localhost:8000/docs
- **Health Check:** http://localhost:8000/health
- **MCP Health:** http://localhost:8000/mcp/health
- **Keys Endpoint:** http://localhost:8000/api/v1/mcp-keys/

---

## ✅ Status

**Backend:** ✅ Complete  
**Testing:** ✅ Verified  
**Docs:** ✅ Complete  
**Frontend:** ⏳ Pending  

---

**Need Help?** See full documentation in `FRONTEND_MCP_KEY_MANAGEMENT.md`

