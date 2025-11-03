# 📬 Message to Frontend Team: MCP API Key Management Feature

**From:** Database Team  
**To:** Frontend/Web Portal Team  
**Date:** October 21, 2025  
**Priority:** Normal  
**Status:** Backend Ready for Integration

---

## 🎯 What We Need

We've built a complete API key management system for the MCP server. We need you to implement the admin UI so SYSTEM_ADMIN users can create and manage API keys for external integrations.

---

## 📦 What's Ready

✅ **Backend API:** 7 REST endpoints fully functional  
✅ **Database:** Model and schema complete  
✅ **Authentication:** Integrated with existing user auth  
✅ **Documentation:** Comprehensive implementation guide  
✅ **Security:** Production-ready with hashing, rate limiting, permissions  

---

## 🎨 What You Need to Build

### 1. **API Keys Management Page** (Admin Only)
- List all API keys in a table
- Search, filter, and sort functionality
- Status badges (active/inactive/expiring)
- Actions: View, Edit, Rotate, Delete

### 2. **Create New Key Modal**
- Form fields: name, description, permissions, rate limit, expiration
- Validation and error handling

### 3. **Key Created Success Modal** ⚠️ **Important!**
- Display full API key (only shown once!)
- Copy to clipboard button
- Download as file option
- Warning that key won't be shown again
- Require confirmation before closing

### 4. **Key Detail/Edit Page**
- View key details (prefix only, not full key)
- Edit description, permissions, rate limit
- Toggle active/inactive
- View usage statistics
- Rotate key button
- Delete key button

---

## 🔗 API Endpoints

**Base URL:** `http://localhost:8000/api/v1/mcp-keys`

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/` | Create new key |
| GET | `/` | List all keys |
| GET | `/{key_id}` | Get key details |
| PUT | `/{key_id}` | Update key |
| DELETE | `/{key_id}` | Delete/deactivate key |
| POST | `/{key_id}/rotate` | Rotate key |
| GET | `/{key_id}/stats` | Get usage stats |

**Authentication:** Use existing JWT token in `Authorization: Bearer <token>` header  
**Access Control:** All endpoints require `role = "SYSTEM_ADMIN"`

---

## 📋 Quick Example: Create Key

**Request:**
```bash
POST /api/v1/mcp-keys/
Authorization: Bearer <admin_jwt_token>
Content-Type: application/json

{
  "key_name": "production-api-key",
  "description": "API key for production AI integration",
  "permissions": ["read", "write"],
  "rate_limit": 100,
  "expires_days": 365
}
```

**Response:**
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

⚠️ **Critical:** The `api_key` field is only returned once during creation!

---

## 🎨 UI Mockups

### Main Page
```
┌─────────────────────────────────────────────────────────┐
│  MCP API Keys                              [+ New Key]  │
├─────────────────────────────────────────────────────────┤
│  Search: [________]  Status: [All ▼]  Perms: [All ▼]   │
├─────────────────────────────────────────────────────────┤
│  Name              │ Prefix      │ Perms  │ Status │ ⋮ │
├────────────────────┼─────────────┼────────┼────────┼───┤
│  production-api    │ mcp_abc...  │ R,W    │ 🟢 Act │ ⋮ │
│  analytics-key     │ mcp_xyz...  │ R      │ 🟢 Act │ ⋮ │
│  old-integration   │ mcp_def...  │ R,W    │ 🔴 Ina │ ⋮ │
└─────────────────────────────────────────────────────────┘
```

### Key Created Modal (Critical!)
```
┌───────────────────────────────────────────────────┐
│  ⚠️  API Key Created - Save This Now!       [×]  │
├───────────────────────────────────────────────────┤
│  This is the ONLY time you'll see the full key.  │
│                                                   │
│  API Key:                                         │
│  ┌─────────────────────────────────────────────┐ │
│  │ mcp_abc123def456ghi789jkl012...       [📋] │ │
│  └─────────────────────────────────────────────┘ │
│                                                   │
│  ☑ I have saved this API key securely            │
│                                                   │
│              [Download]  [Close]                  │
└───────────────────────────────────────────────────┘
```

---

## 📚 Documentation

We've prepared comprehensive documentation for you:

1. **`FRONTEND_MCP_KEY_MANAGEMENT.md`** ⭐ **Start Here!**
   - Complete API reference
   - Request/response examples
   - UI/UX recommendations
   - User workflows
   - Error handling
   - Validation rules
   - Testing checklist

2. **`MCP_KEY_MANAGEMENT_SUMMARY.md`**
   - Technical overview
   - Architecture
   - Security details
   - Deployment steps

3. **API Docs:** http://localhost:8000/docs
   - Interactive API documentation
   - Try endpoints directly

---

## 🚦 Access Control

### Who Can Access
- **ONLY** users with `role = "SYSTEM_ADMIN"`
- All other roles get `403 Forbidden`

### How to Check
```javascript
// Show menu item only for admins
if (currentUser.role === 'SYSTEM_ADMIN') {
  showMenuItem('MCP API Keys');
}
```

### Menu Location
Suggested placement:
```
Settings
  ├── Users
  ├── Account Managers
  ├── Reports & Subscriptions
  └── MCP API Keys  ← New (admin only)
```

---

## ⚠️ Critical Requirements

### 1. One-Time Key Display
- Full API key is **ONLY** shown once during creation
- Must show prominent warning
- Require user confirmation before closing modal
- Provide copy and download options

### 2. Security
- Never display full keys after creation (only prefix)
- Mask keys in logs/debugging
- Use HTTPS in production
- Validate all inputs client-side

### 3. User Experience
- Clear warnings about key permanence
- Confirmation dialogs for destructive actions
- Helpful error messages
- Loading states for async operations

---

## 🧪 Testing

### Test Accounts Needed
- SYSTEM_ADMIN user (can access all features)
- EDITOR user (should get 403)
- VIEWER user (should get 403)

### Test Scenarios
- Create key with all fields
- Create key with only required fields
- Copy key to clipboard
- Download key as file
- List and filter keys
- Update key settings
- Rotate key
- Deactivate key
- Delete key (soft and hard)
- Try accessing as non-admin (should fail)

---

## 📅 Timeline

### Phase 1: Review (1-2 days)
- Review documentation
- Ask questions
- Plan implementation

### Phase 2: Development (1-2 weeks)
- Build UI components
- Integrate with API
- Add validation and error handling

### Phase 3: Testing (3-5 days)
- Unit tests
- Integration tests
- User acceptance testing

### Phase 4: Deployment
- Coordinate with database team
- Deploy to staging
- Deploy to production

---

## 🤝 Support

### Questions?
- **Technical Questions:** [Database Team Channel]
- **API Issues:** Check `/docs` endpoint or contact us
- **Design Questions:** Use the UI mockups in documentation

### Resources
- **Full Documentation:** `FRONTEND_MCP_KEY_MANAGEMENT.md`
- **API Docs:** http://localhost:8000/docs
- **Example Code:** Included in documentation

---

## ✅ Ready to Start?

**Backend Status:** ✅ Complete and tested  
**Documentation:** ✅ Complete  
**Your Next Steps:**
1. Read `FRONTEND_MCP_KEY_MANAGEMENT.md`
2. Test the API endpoints using `/docs`
3. Create tickets/tasks for your team
4. Schedule kickoff meeting if needed
5. Start building! 🚀

---

## 💬 Sample Slack Message

```
Hey @frontend-team! 👋

We've completed the backend for MCP API Key Management. This allows admins to create and manage API keys for external AI integrations.

📦 What's ready:
✅ 7 REST API endpoints
✅ Database schema
✅ Authentication & security
✅ Comprehensive documentation

🎨 What we need:
- Admin UI for key management
- Create/list/edit/delete/rotate keys
- Special handling for one-time key display

📚 Documentation:
Check out `FRONTEND_MCP_KEY_MANAGEMENT.md` in the repo - it has everything you need including API reference, UI mockups, and code examples.

🚀 Timeline:
No rush, but would be great to have this in the next sprint. Let's sync up if you have questions!

Thanks! 🙏
```

---

**Let's build something great together!** 🎉

