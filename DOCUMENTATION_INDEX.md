# NVIDIA Partner Database - Documentation Index

## Overview

This document provides a comprehensive guide to all documentation in the NVIDIA Partner Database project. The documentation is organized into logical categories for easy navigation.

---

## 📁 Documentation Structure

```
/
├── README.md                      # Main project documentation
├── SCHEMA_DOCUMENTATION.md        # Complete database schema reference
├── DOCUMENTATION_INDEX.md         # This file - guide to all documentation
├── docker-compose.yml             # Docker deployment configuration
├── requirements.txt               # Python dependencies
│
├── docs/
│   ├── guides/                    # User guides and quick starts
│   │   ├── MCP_QUICK_START.md
│   │   ├── MCP_TOOLS_QUICK_REFERENCE.md
│   │   ├── MCP_KEY_QUICK_REFERENCE.md
│   │   ├── GENAI_SCORECARD_API_GUIDE.md
│   │   └── HIERARCHICAL_CUSTOMER_EXAMPLE.md
│   │
│   ├── features/                  # Feature-specific documentation
│   │   ├── ACCOUNT_MANAGER_SUBSCRIPTION_SYSTEM.md
│   │   └── MCP_SERVER_TOOLS_DOCUMENTATION.md
│   │
│   ├── operations/                # Operations and administration
│   │   ├── BACKUP_CONFIGURATION.md
│   │   └── WEB_PORTAL_REQUIREMENTS.md
│   │
│   └── archive/                   # Historical documentation
│       └── [40+ archived implementation and progress docs]
│
└── app/
    └── mcp/
        └── README.md              # MCP package technical documentation
```

---

## 📚 Core Documentation

### Essential Reading

#### [README.md](README.md)
**Purpose:** Main project documentation and getting started guide
**Topics:**
- Project overview and features
- Installation instructions (Docker and manual)
- API endpoints and usage
- Data models overview
- Development workflow
- Testing and deployment

#### [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md)
**Purpose:** Complete database schema reference
**Topics:**
- All database tables with field descriptions
- Relationships and foreign keys
- Enum definitions (20+ enums)
- Business rules and validation
- Hierarchical customer structure
- Search and analytics requirements
- Team-of-Four employee assignments

---

## 🚀 Quick Start Guides

### [MCP Quick Start](docs/guides/MCP_QUICK_START.md)
**Get started with MCP server in 5 minutes**
- Start the server
- List available tools
- Call your first tool
- Common tool examples
- Troubleshooting

### [GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md)
**Complete API reference for partner GenAI assessments**
- All 12 API endpoints
- Request/response examples
- Enum values reference
- Common use cases
- Error handling

### [Hierarchical Customer Example](docs/guides/HIERARCHICAL_CUSTOMER_EXAMPLE.md)
**Working with customer hierarchies**
- Parent-child relationships
- Hierarchy queries
- Use cases (government, enterprise, education)
- API examples

### [MCP Tools Quick Reference](docs/guides/MCP_TOOLS_QUICK_REFERENCE.md)
**Quick reference for all 14 MCP tools**
- Tool names and descriptions
- Parameter reference
- Response formats
- Usage examples

### [MCP Key Management Quick Reference](docs/guides/MCP_KEY_QUICK_REFERENCE.md)
**Managing MCP API keys**
- Creating API keys
- Permission management
- Key rotation
- Usage tracking

---

## 🔧 Feature Documentation

### [Account Manager Subscription System](docs/features/ACCOUNT_MANAGER_SUBSCRIPTION_SYSTEM.md)
**Purpose:** Complete guide to account manager report subscriptions
**Topics:**
- System overview
- Database tables (account_managers, reports, subscriptions)
- Report types and filtering
- Subscription management
- API endpoints
- Use cases and examples

### [MCP Server Tools Documentation](docs/features/MCP_SERVER_TOOLS_DOCUMENTATION.md)
**Purpose:** Detailed MCP server implementation guide
**Topics:**
- Server architecture
- Tool definitions and schemas
- Authentication and rate limiting
- Adding new tools
- Best practices

---

## 🛠️ Operations Documentation

### [Backup Configuration](docs/operations/BACKUP_CONFIGURATION.md)
**Purpose:** Database backup and recovery procedures
**Topics:**
- Backup schedules
- Restoration procedures
- Disaster recovery
- Testing backups

### [Web Portal Requirements](docs/operations/WEB_PORTAL_REQUIREMENTS.md)
**Purpose:** Requirements for the web portal frontend
**Topics:**
- Feature requirements
- API integration points
- User authentication
- UI/UX guidelines

---

## 💻 Technical Documentation

### [MCP Package README](app/mcp/README.md)
**Purpose:** Technical documentation for the MCP package
**Topics:**
- Package structure
- Component overview (server, tools, implementations)
- Adding new tools
- Authentication manager
- Response formatting
- Error handling

---

## 📖 Common Tasks

### Getting Started
1. Read [README.md](README.md) for installation
2. Review [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md) for data models
3. Follow [MCP Quick Start](docs/guides/MCP_QUICK_START.md) to test the server

### Working with MCP
1. [MCP Quick Start](docs/guides/MCP_QUICK_START.md) - Get up and running
2. [MCP Tools Reference](docs/guides/MCP_TOOLS_QUICK_REFERENCE.md) - Tool reference
3. [MCP Package README](app/mcp/README.md) - Technical details
4. [MCP Server Tools](docs/features/MCP_SERVER_TOOLS_DOCUMENTATION.md) - Full implementation guide

### Working with GenAI Scorecards
1. [GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md) - Complete API reference
2. [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md) - Database schema

### Working with Customers
1. [Hierarchical Customer Example](docs/guides/HIERARCHICAL_CUSTOMER_EXAMPLE.md) - Hierarchy guide
2. [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md) - Customer table schema
3. [README.md](README.md#customers) - Customer API endpoints

### Administration
1. [Backup Configuration](docs/operations/BACKUP_CONFIGURATION.md) - Backup procedures
2. [Web Portal Requirements](docs/operations/WEB_PORTAL_REQUIREMENTS.md) - Frontend integration

---

## 🗂️ Archived Documentation

The `docs/archive/` directory contains 40+ historical documents including:
- Implementation notes and summaries
- Team communication records
- Feature request documentation
- Progress tracking documents
- Authentication analysis and options
- Schema design iterations

**Note:** Archived documents are kept for historical reference but may contain outdated information. Always refer to the current documentation above.

---

## 🔍 Finding What You Need

### By Role

**Developer (Backend):**
- [README.md](README.md) - Setup and API
- [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md) - Database
- [MCP Package README](app/mcp/README.md) - MCP implementation

**Developer (Frontend):**
- [README.md](README.md) - API endpoints
- [Web Portal Requirements](docs/operations/WEB_PORTAL_REQUIREMENTS.md) - Frontend requirements
- [GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md) - API reference

**Account Manager:**
- [Account Manager Subscription System](docs/features/ACCOUNT_MANAGER_SUBSCRIPTION_SYSTEM.md) - Report subscriptions
- [GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md) - Partner assessments

**DevOps/SRE:**
- [README.md](README.md#docker-deployment) - Deployment
- [Backup Configuration](docs/operations/BACKUP_CONFIGURATION.md) - Backups
- `docker-compose.yml` - Configuration

**AI/ML Engineer:**
- [MCP Quick Start](docs/guides/MCP_QUICK_START.md) - Get started
- [MCP Tools Reference](docs/guides/MCP_TOOLS_QUICK_REFERENCE.md) - Tool reference
- [MCP Server Tools](docs/features/MCP_SERVER_TOOLS_DOCUMENTATION.md) - Implementation

### By Topic

**Database:**
- [SCHEMA_DOCUMENTATION.md](SCHEMA_DOCUMENTATION.md)

**API:**
- [README.md](README.md#api-endpoints)
- [GenAI Scorecard API Guide](docs/guides/GENAI_SCORECARD_API_GUIDE.md)

**MCP:**
- [MCP Quick Start](docs/guides/MCP_QUICK_START.md)
- [MCP Tools Reference](docs/guides/MCP_TOOLS_QUICK_REFERENCE.md)
- [MCP Package README](app/mcp/README.md)

**Deployment:**
- [README.md](README.md#docker-deployment)
- [Backup Configuration](docs/operations/BACKUP_CONFIGURATION.md)

---

## 📝 Documentation Standards

All documentation in this project follows these standards:
- Markdown format (.md files)
- Clear headings and table of contents
- Code examples with syntax highlighting
- Business rules clearly stated
- Examples and use cases included
- Last updated date at bottom

---

## 🤝 Contributing to Documentation

When adding or updating documentation:
1. Place it in the appropriate directory (guides/, features/, or operations/)
2. Update this index with a link and description
3. Follow the documentation standards above
4. Include practical examples
5. Update the README.md if adding new major features

---

**Last Updated:** November 3, 2025  
**Documentation Version:** 2.0  
**Project:** NVIDIA Partner Database

