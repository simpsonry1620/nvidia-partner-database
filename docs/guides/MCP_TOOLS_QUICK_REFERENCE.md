# MCP Tools Quick Reference Card
**NVIDIA Partner Database - Model Context Protocol**

---

## 🔐 Authentication (REQUIRED)
```bash
X-API-Key: mcp_mdKOv81_X3_XoIrGE3HUvBMpEZyRiUbCfo7RG4BWgZQ
```

---

## 📋 Quick Tool Reference (12 Tools)

### **Partner Tools (3)**
| Tool | Required Params | Optional Params |
|------|----------------|-----------------|
| `get_partners` | - | partner_type, partner_tier, industry, limit, offset |
| `get_partner_by_id` | partner_id | - |

### **Customer Tools (4)**
| Tool | Required Params | Optional Params |
|------|----------------|-----------------|
| `get_customers` | - | customer_type, industry, hierarchy_level, parent_customer_id, company_size, limit, offset |
| `get_customer_by_id` | customer_id | - |
| `get_customer_hierarchy` | customer_id | max_depth, include_metrics |

### **Analytics Tools (3)**
| Tool | Required Params | Optional Params |
|------|----------------|-----------------|
| `get_industry_analysis` | - | analysis_type, include_metrics, hierarchy_level |
| `get_partner_statistics` | - | group_by |
| `get_customer_statistics` | - | group_by |

### **Other Tools (2)**
| Tool | Required Params | Optional Params |
|------|----------------|-----------------|
| `get_account_managers` | - | role, include_assignments, limit |
| `get_genai_scorecards` | - | partner_id, min_total_score, limit |
| `get_events` | - | event_type, start_date, end_date, limit |
| `get_event_attendance` | - | event_id, partner_id, customer_id, participation_type |

---

## 🚀 Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/mcp/tools` | List all tools |
| POST | `/mcp/tools/call` | Execute tool |
| GET | `/mcp/tools/{name}` | Get tool info |
| GET | `/mcp/auth/status` | Check auth status |
| GET | `/mcp/health` | Health check |
| GET | `/mcp/info` | Server info |

---

## 📝 Example Call

```bash
curl -X POST 'http://localhost:8000/mcp/tools/call' \
  -H 'Content-Type: application/json' \
  -H 'X-API-Key: YOUR_KEY' \
  -d '{
    "name": "get_partners",
    "arguments": {
      "partner_type": "SP",
      "partner_tier": "Elite",
      "limit": 10
    }
  }'
```

---

## 🎯 Common Filters

### **Partner Types:**
`SP`, `OEM`, `ISV`, `CSP`, `GSI`, `FSI`, `Inception`, `Storage`, `Specialty OEM`, `Defense Disruptors`, `SDP`, `Distribution`

### **Partner Tiers:**
`Elite`, `Preferred`, `Partner`

### **Customer Types:**
`ENTERPRISE`, `SMB`, `STARTUP`

### **Company Sizes:**
`SMALL`, `MEDIUM`, `LARGE`, `ENTERPRISE`

### **Industries:**
`Technology`, `Healthcare`, `Finance`, `Manufacturing`, `Retail`, `Energy`, `Education`, `Government`, `Telecommunications`, etc.

---

## 🔑 API Key Management

```bash
# Create Key (SYSTEM_ADMIN only)
POST /api/v1/mcp-keys/

# List Keys
GET /api/v1/mcp-keys/

# Delete Key
DELETE /api/v1/mcp-keys/{id}
```

---

## ⚡ Rate Limits
- **100 requests/minute** per API key (default)
- Configurable per key
- HTTP 429 when exceeded

---

## 🐛 Quick Troubleshooting

| Error | Solution |
|-------|----------|
| 401 | Add `X-API-Key` header |
| 403 | Check key permissions (read/write) |
| 429 | Rate limit - wait 60 seconds |
| Tool not found | Check spelling, use `/mcp/tools` |

---

**Full Docs:** `/MCP_SERVER_TOOLS_DOCUMENTATION.md`

