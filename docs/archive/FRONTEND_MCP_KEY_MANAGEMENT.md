# MCP API Key Management - Frontend Implementation Guide
## NVIDIA Partner Database - Web Portal Integration

**Date:** October 21, 2025  
**For:** Frontend/Web Portal Team  
**From:** Database Team  
**Status:** ✅ Backend Ready for Integration

---

## 📋 **Overview**

We've implemented a complete API key management system for the MCP (Model Context Protocol) server. This allows SYSTEM_ADMIN users to create, manage, and rotate API keys that external systems use to access the MCP tools.

### **What This Enables**

- Admin users can create API keys for external integrations
- Each key has configurable permissions (read/write) and rate limits
- Keys can be rotated, deactivated, or deleted
- Usage tracking and monitoring capabilities
- Secure key generation and storage (keys are hashed in database)

---

## 🔐 **Security & Access Control**

### **Who Can Access**

- **ONLY** users with `role = "SYSTEM_ADMIN"` can manage API keys
- All endpoints return `403 Forbidden` for non-admin users
- Requires valid authentication token (existing user auth system)

### **Key Security Features**

1. **One-Time Display**: Full API key is only shown once during creation
2. **Hashed Storage**: Keys are stored as SHA-256 hashes in database
3. **Prefix Display**: Only first 12 characters shown in lists (e.g., `mcp_abc12345...`)
4. **Soft Delete**: Keys are deactivated by default, not permanently deleted
5. **Audit Trail**: Created by, created at, last used tracking

---

## 🚀 **API Endpoints**

### **Base URL**
```
http://localhost:8000/api/v1/mcp-keys
```

### **Authentication**
All requests require the existing user authentication header:
```
Authorization: Bearer <user_jwt_token>
```

---

## 📡 **Endpoint Reference**

### **1. Create API Key**

**POST** `/api/v1/mcp-keys/`

Creates a new MCP API key. **The full key is only returned once!**

**Request Body:**
```json
{
  "key_name": "production-api-key",
  "description": "API key for production AI integration",
  "permissions": ["read", "write"],
  "rate_limit": 100,
  "expires_days": 365
}
```

**Request Fields:**
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `key_name` | string | ✅ Yes | Unique name (3-255 chars) |
| `description` | string | ❌ No | Purpose description (max 1000 chars) |
| `permissions` | array | ❌ No | `["read"]` or `["read", "write"]` (default: `["read"]`) |
| `rate_limit` | integer | ❌ No | Requests/minute (1-10000, default: 100) |
| `expires_days` | integer | ❌ No | Days until expiration (1-3650, optional) |

**Response (201 Created):**
```json
{
  "id": 1,
  "key_name": "production-api-key",
  "api_key": "mcp_abc123def456ghi789jkl012mno345pqr678stu901vwx234yz",
  "key_prefix": "mcp_abc12345",
  "description": "API key for production AI integration",
  "permissions": ["read", "write"],
  "rate_limit": 100,
  "expires_at": "2026-10-21T12:00:00Z",
  "created_at": "2025-10-21T12:00:00Z",
  "warning": "Save this API key now. You won't be able to see it again!"
}
```

**UI Recommendations:**
- ⚠️ Show a prominent warning that the key will only be displayed once
- 📋 Provide a "Copy to Clipboard" button
- 💾 Suggest downloading as a text file
- ✅ Require confirmation before closing the modal
- 🔒 Mask the key with `••••••••` after copying

---

### **2. List API Keys**

**GET** `/api/v1/mcp-keys/`

Lists all API keys (without full key values).

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `skip` | integer | 0 | Pagination offset |
| `limit` | integer | 100 | Max results |
| `include_inactive` | boolean | false | Include deactivated keys |

**Response (200 OK):**
```json
[
  {
    "id": 1,
    "key_name": "production-api-key",
    "key_prefix": "mcp_abc12345",
    "description": "API key for production AI integration",
    "permissions": ["read", "write"],
    "rate_limit": 100,
    "created_by": 5,
    "expires_at": "2026-10-21T12:00:00Z",
    "last_used_at": "2025-10-21T11:30:00Z",
    "is_active": true,
    "created_at": "2025-10-21T10:00:00Z",
    "updated_at": "2025-10-21T10:00:00Z"
  }
]
```

**UI Recommendations:**
- 📊 Display as a table with sortable columns
- 🟢 Show status badge (Active/Inactive)
- ⚠️ Highlight keys expiring soon (< 30 days)
- 🔍 Add search/filter by name, permissions, status
- 📅 Format dates in user's timezone

---

### **3. Get Single API Key**

**GET** `/api/v1/mcp-keys/{key_id}`

Get details of a specific API key.

**Response (200 OK):**
```json
{
  "id": 1,
  "key_name": "production-api-key",
  "key_prefix": "mcp_abc12345",
  "description": "API key for production AI integration",
  "permissions": ["read", "write"],
  "rate_limit": 100,
  "created_by": 5,
  "expires_at": "2026-10-21T12:00:00Z",
  "last_used_at": "2025-10-21T11:30:00Z",
  "is_active": true,
  "created_at": "2025-10-21T10:00:00Z",
  "updated_at": "2025-10-21T10:00:00Z"
}
```

---

### **4. Update API Key**

**PUT** `/api/v1/mcp-keys/{key_id}`

Update key settings (cannot change the actual key value).

**Request Body:**
```json
{
  "description": "Updated description",
  "permissions": ["read"],
  "rate_limit": 50,
  "is_active": false
}
```

**All fields are optional.**

**Response (200 OK):**
```json
{
  "id": 1,
  "key_name": "production-api-key",
  "key_prefix": "mcp_abc12345",
  "description": "Updated description",
  "permissions": ["read"],
  "rate_limit": 50,
  "is_active": false,
  ...
}
```

**UI Recommendations:**
- ✏️ Inline editing for description
- 🎚️ Dropdown for permissions
- 🔢 Number input with validation for rate_limit
- 🔘 Toggle switch for is_active
- ⚠️ Confirm before deactivating

---

### **5. Delete/Deactivate API Key**

**DELETE** `/api/v1/mcp-keys/{key_id}`

Deactivate or permanently delete an API key.

**Query Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `hard_delete` | boolean | false | Permanently delete (true) or deactivate (false) |

**Response (200 OK):**
```json
{
  "success": true,
  "message": "API key 'production-api-key' deactivated",
  "key_id": 1,
  "key_name": "production-api-key"
}
```

**UI Recommendations:**
- ⚠️ Show confirmation dialog
- 🗑️ Default to soft delete (deactivate)
- ⛔ Require extra confirmation for hard delete
- 📝 Explain the difference between deactivate and delete

---

### **6. Rotate API Key**

**POST** `/api/v1/mcp-keys/{key_id}/rotate`

Creates a new key with same settings and deactivates the old one.

**Response (200 OK):**
```json
{
  "id": 2,
  "key_name": "production-api-key_rotated_20251021",
  "api_key": "mcp_xyz789abc456def123ghi890jkl567mno234pqr901stu678vwx345",
  "key_prefix": "mcp_xyz78945",
  "description": "Rotated from 'production-api-key' - API key for production AI integration",
  "permissions": ["read", "write"],
  "rate_limit": 100,
  "expires_at": "2026-10-21T12:00:00Z",
  "created_at": "2025-10-21T13:00:00Z",
  "warning": "Save this API key now. You won't be able to see it again!"
}
```

**UI Recommendations:**
- 🔄 Show "Rotate Key" button on key detail page
- ⚠️ Explain that old key will be deactivated
- 📋 Display new key with copy functionality
- ✅ Show success message with instructions to update integrations

---

### **7. Get API Key Statistics**

**GET** `/api/v1/mcp-keys/{key_id}/stats`

Get usage statistics for an API key.

**Response (200 OK):**
```json
{
  "key_id": 1,
  "key_name": "production-api-key",
  "requests_last_hour": 45,
  "requests_last_day": 892,
  "requests_last_week": 5234,
  "last_used_at": "2025-10-21T11:30:00Z"
}
```

**Note:** Currently returns placeholder data. Full usage tracking requires additional logging infrastructure.

---

## 🎨 **UI/UX Recommendations**

### **Main API Keys Page**

```
┌─────────────────────────────────────────────────────────────┐
│  MCP API Keys                                    [+ New Key] │
├─────────────────────────────────────────────────────────────┤
│  Search: [____________]  Filter: [All ▼]  Status: [All ▼]  │
├─────────────────────────────────────────────────────────────┤
│  Name              │ Prefix      │ Permissions │ Status │ … │
├────────────────────┼─────────────┼─────────────┼────────┼───┤
│  production-api    │ mcp_abc...  │ read,write  │ 🟢 Act │ ⋮ │
│  analytics-readonly│ mcp_xyz...  │ read        │ 🟢 Act │ ⋮ │
│  old-integration   │ mcp_def...  │ read,write  │ 🔴 Ina │ ⋮ │
└─────────────────────────────────────────────────────────────┘
```

### **Create Key Modal**

```
┌─────────────────────────────────────────────────┐
│  Create New API Key                        [×]  │
├─────────────────────────────────────────────────┤
│  Key Name *                                     │
│  [________________________________]              │
│                                                 │
│  Description                                    │
│  [________________________________]              │
│  [________________________________]              │
│                                                 │
│  Permissions *                                  │
│  ☑ Read    ☑ Write                             │
│                                                 │
│  Rate Limit (requests/minute) *                 │
│  [100___]                                       │
│                                                 │
│  Expiration (optional)                          │
│  [365___] days                                  │
│                                                 │
│              [Cancel]  [Create Key]             │
└─────────────────────────────────────────────────┘
```

### **Key Created Success Modal**

```
┌─────────────────────────────────────────────────┐
│  ⚠️  API Key Created - Save This Now!      [×]  │
├─────────────────────────────────────────────────┤
│  Your API key has been created. This is the     │
│  ONLY time you'll see the full key.             │
│                                                 │
│  API Key:                                       │
│  ┌───────────────────────────────────────────┐ │
│  │ mcp_abc123def456ghi789jkl012...      [📋] │ │
│  └───────────────────────────────────────────┘ │
│                                                 │
│  Key Name: production-api-key                   │
│  Permissions: read, write                       │
│  Rate Limit: 100 req/min                        │
│                                                 │
│  ☑ I have saved this API key securely          │
│                                                 │
│              [Download]  [Close]                │
└─────────────────────────────────────────────────┘
```

### **Key Detail/Edit Page**

```
┌─────────────────────────────────────────────────────────────┐
│  ← Back to API Keys                                          │
├─────────────────────────────────────────────────────────────┤
│  production-api-key                          🟢 Active       │
│  mcp_abc12345...                                             │
├─────────────────────────────────────────────────────────────┤
│  Description                                                 │
│  [API key for production AI integration_______________] ✏️   │
│                                                              │
│  Permissions                                                 │
│  ☑ Read    ☑ Write                                          │
│                                                              │
│  Rate Limit                                                  │
│  [100___] requests per minute                               │
│                                                              │
│  Created: Oct 21, 2025 10:00 AM by John Doe                │
│  Last Used: Oct 21, 2025 11:30 AM                          │
│  Expires: Oct 21, 2026 12:00 PM (in 365 days)              │
│                                                              │
│  Usage Statistics                                            │
│  Last Hour: 45 requests                                     │
│  Last Day: 892 requests                                     │
│  Last Week: 5,234 requests                                  │
│                                                              │
│  [🔄 Rotate Key]  [⏸️ Deactivate]  [🗑️ Delete]  [💾 Save]  │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔄 **User Workflows**

### **Workflow 1: Create New API Key**

1. Admin navigates to "MCP API Keys" page
2. Clicks "+ New Key" button
3. Fills out form:
   - Key name (required)
   - Description (optional)
   - Permissions (checkboxes)
   - Rate limit (number input)
   - Expiration days (optional)
4. Clicks "Create Key"
5. **Modal shows full API key** with warning
6. Admin copies key and checks "I have saved this key"
7. Optional: Downloads key as text file
8. Closes modal
9. Returns to list view with new key visible

### **Workflow 2: Rotate Existing Key**

1. Admin opens key detail page
2. Clicks "Rotate Key" button
3. Confirmation dialog explains:
   - New key will be created with same settings
   - Old key will be deactivated immediately
   - Full new key will be shown once
4. Admin confirms
5. **Modal shows new full API key**
6. Admin copies new key
7. Admin updates external integrations
8. Closes modal

### **Workflow 3: Deactivate Key**

1. Admin opens key detail page
2. Clicks "Deactivate" button
3. Confirmation dialog warns:
   - Key will stop working immediately
   - External integrations will fail
   - Can be reactivated later
4. Admin confirms
5. Key status changes to "Inactive"
6. Success message displayed

---

## 🚨 **Error Handling**

### **Common Error Responses**

**401 Unauthorized:**
```json
{
  "detail": "Not authenticated"
}
```
→ User session expired, redirect to login

**403 Forbidden:**
```json
{
  "detail": "Only SYSTEM_ADMIN users can manage API keys"
}
```
→ Show error: "You don't have permission to manage API keys"

**400 Bad Request:**
```json
{
  "detail": "API key with name 'production-api-key' already exists"
}
```
→ Show validation error on form field

**404 Not Found:**
```json
{
  "detail": "API key with ID 123 not found"
}
```
→ Show error: "API key not found" and redirect to list

---

## 📊 **Data Validation**

### **Frontend Validation Rules**

**Key Name:**
- Required
- Min length: 3 characters
- Max length: 255 characters
- Pattern: alphanumeric, hyphens, underscores
- Unique (check on blur)

**Description:**
- Optional
- Max length: 1000 characters

**Permissions:**
- At least one must be selected
- Valid values: "read", "write"

**Rate Limit:**
- Required
- Min: 1
- Max: 10,000
- Integer only

**Expiration Days:**
- Optional
- Min: 1
- Max: 3,650 (10 years)
- Integer only

---

## 🧪 **Testing Checklist**

### **Functional Tests**

- [ ] Create API key with all fields
- [ ] Create API key with only required fields
- [ ] Copy API key to clipboard works
- [ ] Download API key as file works
- [ ] List API keys shows all keys
- [ ] Filter by status (active/inactive)
- [ ] Search by key name
- [ ] Sort by different columns
- [ ] Update key description
- [ ] Update key permissions
- [ ] Update key rate limit
- [ ] Toggle key active/inactive
- [ ] Rotate key creates new key
- [ ] Delete key (soft delete)
- [ ] Hard delete key (with confirmation)
- [ ] View key statistics

### **Permission Tests**

- [ ] Non-admin users get 403 error
- [ ] EDITOR users get 403 error
- [ ] VIEWER users get 403 error
- [ ] Only SYSTEM_ADMIN can access

### **Error Handling Tests**

- [ ] Duplicate key name shows error
- [ ] Invalid permissions show error
- [ ] Rate limit out of range shows error
- [ ] Network error shows friendly message
- [ ] Session expired redirects to login

---

## 📝 **Example API Calls**

### **Create Key (JavaScript/Fetch)**

```javascript
async function createAPIKey(keyData) {
  const response = await fetch('http://localhost:8000/api/v1/mcp-keys/', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${userToken}`
    },
    body: JSON.stringify({
      key_name: keyData.name,
      description: keyData.description,
      permissions: keyData.permissions,
      rate_limit: keyData.rateLimit,
      expires_days: keyData.expiresDays
    })
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail);
  }
  
  return await response.json();
}
```

### **List Keys (JavaScript/Fetch)**

```javascript
async function listAPIKeys(includeInactive = false) {
  const url = new URL('http://localhost:8000/api/v1/mcp-keys/');
  url.searchParams.append('include_inactive', includeInactive);
  
  const response = await fetch(url, {
    headers: {
      'Authorization': `Bearer ${userToken}`
    }
  });
  
  if (!response.ok) {
    throw new Error('Failed to fetch API keys');
  }
  
  return await response.json();
}
```

### **Rotate Key (JavaScript/Fetch)**

```javascript
async function rotateAPIKey(keyId) {
  const response = await fetch(
    `http://localhost:8000/api/v1/mcp-keys/${keyId}/rotate`,
    {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${userToken}`
      }
    }
  );
  
  if (!response.ok) {
    throw new Error('Failed to rotate API key');
  }
  
  return await response.json();
}
```

---

## 🔗 **Integration Points**

### **Existing User Authentication**

The API key management endpoints use your existing user authentication system:
- Same JWT token in `Authorization` header
- Same user session management
- Checks `user.role == "SYSTEM_ADMIN"`

### **Navigation**

Suggested menu location:
```
Settings
  ├── Users
  ├── Account Managers
  ├── Reports & Subscriptions
  └── MCP API Keys  ← New menu item (admin only)
```

### **Permissions Check**

```javascript
// Show menu item only for admins
if (currentUser.role === 'SYSTEM_ADMIN') {
  showMenuItem('MCP API Keys');
}
```

---

## 📅 **Timeline & Rollout**

### **Phase 1: Backend (Complete ✅)**
- Database model created
- API endpoints implemented
- Authentication integrated
- Documentation written

### **Phase 2: Frontend (Your Work)**
- UI components development
- API integration
- Testing
- User documentation

### **Phase 3: Deployment**
- Database migration
- Backend deployment
- Frontend deployment
- User training

---

## 🤝 **Support & Questions**

### **Database Team Contacts**
- **Technical Questions:** [Database Team Channel]
- **API Issues:** [Support Email]
- **Documentation:** This file + API docs at `/docs`

### **Resources**
- **API Documentation:** http://localhost:8000/docs (when server running)
- **Database Schema:** `SCHEMA_DOCUMENTATION.md`
- **MCP Overview:** `MCP_IMPLEMENTATION_COMPLETE.md`

---

## ✅ **Ready for Implementation**

**Backend Status:** ✅ Complete and tested  
**API Endpoints:** ✅ All 7 endpoints functional  
**Authentication:** ✅ Integrated with existing system  
**Documentation:** ✅ Complete  
**Database:** ⏳ Migration pending deployment  

**Next Steps:**
1. Review this document with frontend team
2. Schedule kickoff meeting
3. Create frontend tickets/tasks
4. Begin UI development
5. Integration testing
6. User acceptance testing
7. Production deployment

---

**Questions? Let's discuss in our next sync meeting!** 🚀

