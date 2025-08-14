# Industry Hierarchy Implementation Guide

## Overview

This document describes the implementation of a comprehensive industry hierarchy system for the NVIDIA Partner Database. The system enables:

1. **LLM Exploration**: AI agents can query and explore industry categories
2. **Frontend Categorization**: UI teams can build proper categorization tools
3. **Hierarchical Reporting**: Analytics and reporting with industry breakdowns
4. **Future Expansion**: Easy addition of new industries and sub-categories

## Architecture

### Database Design

The system uses a **self-referencing hierarchical table** (`industry_hierarchies`) with the following structure:

```
industry_hierarchies
├── id (Primary Key)
├── name (Display name)
├── code (Short identifier)
├── description (LLM context)
├── level (0-5 hierarchy depth)
├── level_name (Human-readable level)
├── parent_id (Self-referencing FK)
├── root_id (Top-level ancestor)
├── level1_id through level4_id (Fast ancestor tracking)
├── sort_order (Display ordering)
├── is_leaf (End of branch flag)
├── is_active (Soft delete)
└── timestamps
```

### Key Features

- **Unlimited Depth**: Currently supports 5 levels, easily expandable
- **Fast Queries**: Ancestor tracking columns enable efficient reporting
- **Soft Deletes**: Maintains referential integrity
- **Flexible Structure**: Each level can have multiple children

## Implementation Details

### 1. Level 0 Industries (Top-Level)

The system includes 20 top-level industry categories:

- Architecture, Engineering, Construction, and Operations
- Automotive
- Consumer Internet
- Distribution
- Energy
- Financial Services
- Gaming
- General Independent Software Vendor
- Global Public Sector
- Healthcare and Life Sciences
- Industrial and Manufacturing
- Media and Entertainment
- OEM
- **US Public Sector** (Fully detailed)
- Restaurants and Quick Service
- Retail and Consumer Packaged Goods
- Robotics
- Smart Cities and Spaces
- Supercomputing
- Telecommunications

### 2. US Public Sector Hierarchy

The US Public Sector has been fully implemented with 5 levels:

```
US Public Sector (Level 0)
├── US Federal (Level 1)
│   ├── Civilian (Level 2)
│   │   ├── Executive Branch (Level 3)
│   │   │   ├── Department of Agriculture (Level 4)
│   │   │   │   ├── Food and Nutrition Service (Level 5)
│   │   │   │   └── Forest Service (Level 5)
│   │   │   ├── Department of Commerce (Level 4)
│   │   │   │   ├── NOAA (Level 5)
│   │   │   │   └── U.S. Census Bureau (Level 5)
│   │   │   └── ... (15 departments total)
│   │   ├── Legislative Branch (Level 3)
│   │   ├── Judicial Branch (Level 3)
│   │   └── Civilian-Specific Vendor (Level 3)
│   ├── Department of Defense (Level 2)
│   │   ├── US Air Force (Level 3)
│   │   ├── US Army (Level 3)
│   │   ├── US Navy (Level 3)
│   │   ├── US Marine Corps (Level 3)
│   │   └── DoD-Specific Vendor (Level 3)
│   ├── Intelligence Community (Level 2)
│   └── US Federal Vendor (Level 2)
└── State Local and Education (Level 1)
    ├── State Level Government (Level 2)
    ├── Local Government (Level 2)
    └── Education (Level 2)
```

## API Endpoints

### Base URL: `/api/v1/industry-hierarchies`

#### 1. Get All Hierarchies
```http
GET /?level=0&parent_id=1&root_id=15&is_active=true
```

**Parameters:**
- `level`: Filter by hierarchy level (0-5)
- `parent_id`: Filter by parent ID
- `root_id`: Filter by root ID
- `is_active`: Filter by active status

**Use Cases:**
- LLM exploration of industry categories
- Frontend dropdown population
- Reporting and analytics

#### 2. Get Hierarchy Tree
```http
GET /tree?root_id=15&max_depth=5
```

**Parameters:**
- `root_id`: Root ID to build tree from (optional)
- `max_depth`: Maximum depth to include (default: 5)

**Use Cases:**
- Frontend tree displays
- LLM exploration of complete hierarchies
- Navigation interfaces

#### 3. Search Hierarchies
```http
GET /search?q=Department&level=4
```

**Parameters:**
- `q`: Search term for names and descriptions
- `level`: Filter by hierarchy level (optional)

**Use Cases:**
- LLM exploration to find relevant categories
- Frontend search functionality
- Category discovery

#### 4. US Public Sector Tree
```http
GET /us-public-sector
```

**Returns:** Complete US Public Sector hierarchy tree

**Use Cases:**
- Specialized endpoint for US Public Sector
- Government-focused applications
- Compliance and reporting

#### 5. CRUD Operations
- `POST /` - Create new hierarchy node
- `PUT /{id}` - Update existing node
- `DELETE /{id}` - Soft delete node
- `GET /{id}` - Get specific node

## LLM Integration

### Agentic Behavior Support

The API is designed to enable LLM agents to:

1. **Explore Categories**: Query all levels and understand relationships
2. **Find Relevant Industries**: Search for specific categories
3. **Understand Context**: Get descriptions and hierarchical paths
4. **Make Recommendations**: Suggest appropriate industry classifications

### Example LLM Queries

```python
# Get all top-level industries
GET /api/v1/industry-hierarchies/?level=0

# Explore US Public Sector structure
GET /api/v1/industry-hierarchies/us-public-sector

# Find departments related to "health"
GET /api/v1/industry-hierarchies/search?q=health

# Get children of a specific category
GET /api/v1/industry-hierarchies/?parent_id=25
```

## Frontend Integration

### Categorization Tools

Frontend teams can build:

1. **Tree Selectors**: Hierarchical dropdowns
2. **Search Interfaces**: Category discovery tools
3. **Path Displays**: Show full category paths
4. **Validation**: Ensure proper industry assignment

### Example Frontend Usage

```javascript
// Get industry tree for dropdown
const response = await fetch('/api/v1/industry-hierarchies/tree');
const industries = await response.json();

// Build hierarchical dropdown
function buildDropdown(industries) {
    return industries.map(industry => ({
        value: industry.id,
        label: industry.name,
        children: industry.children ? buildDropdown(industry.children) : null
    }));
}
```

## Customer Assignment

### New Customer Model

Customers now link to industry hierarchies via `industry_hierarchy_id`:

```python
class Customer(Base):
    # ... existing fields ...
    
    # NEW: Industry classification via hierarchy
    industry_hierarchy_id = Column(Integer, ForeignKey('industry_hierarchies.id'), nullable=True)
    
    # LEGACY: Keep for backward compatibility
    industry = Column(Enum(Industry), nullable=True)
    sub_industry = Column(String(255), nullable=True)
```

### Migration Strategy

1. **Phase 1**: Add new field, keep legacy fields
2. **Phase 2**: Migrate existing customers to new system
3. **Phase 3**: Remove legacy fields (after validation)

## Database Migration

### Running the Migration

```bash
# Apply the migration
docker exec -it nvidia-partner-app alembic upgrade head

# Seed the hierarchy data
python scripts/seed_industry_hierarchy.py
```

### Migration File: `001_add_industry_hierarchy.py`

- Creates `industry_hierarchies` table
- Adds `industry_hierarchy_id` to customers
- Creates necessary indexes and constraints

## Usage Examples

### 1. LLM Agent Exploration

```python
# Agent wants to understand industry structure
response = requests.get('/api/v1/industry-hierarchies/?level=0')
top_level = response.json()

# Agent explores US Public Sector
response = requests.get('/api/v1/industry-hierarchies/us-public-sector')
us_public = response.json()

# Agent searches for specific categories
response = requests.get('/api/v1/industry-hierarchies/search?q=defense')
defense_categories = response.json()
```

### 2. Frontend Categorization

```javascript
// Build industry selector
const IndustrySelector = () => {
    const [industries, setIndustries] = useState([]);
    
    useEffect(() => {
        fetch('/api/v1/industry-hierarchies/tree')
            .then(res => res.json())
            .then(setIndustries);
    }, []);
    
    return (
        <TreeSelect
            treeData={buildTreeData(industries)}
            placeholder="Select Industry"
            treeDefaultExpandAll
        />
    );
};
```

### 3. Customer Assignment

```python
# Assign customer to specific industry
customer.industry_hierarchy_id = 45  # Department of Defense
customer.save()

# Get customer's industry path
hierarchy = customer.industry_hierarchy
full_path = hierarchy.full_path  # "US Public Sector > US Federal > Department of Defense"
```

## Benefits

### 1. **LLM Enablement**
- Structured data for AI exploration
- Clear hierarchical relationships
- Rich context and descriptions

### 2. **Frontend Development**
- Clean API for UI components
- Flexible tree structures
- Search and filtering capabilities

### 3. **Data Quality**
- Consistent industry classification
- Hierarchical validation
- Easy maintenance and updates

### 4. **Future Expansion**
- Add new industries easily
- Extend existing hierarchies
- Support for unlimited depth

## Maintenance

### Adding New Industries

1. Use the API to create new nodes
2. Update ancestor tracking automatically
3. Maintain sort order and descriptions

### Updating Hierarchies

1. Use PUT endpoints for modifications
2. Ancestor tracking updates automatically
3. Soft deletes maintain referential integrity

### Monitoring

- Track API usage patterns
- Monitor hierarchy depth and complexity
- Validate customer assignments

## Conclusion

The industry hierarchy system provides a robust foundation for:

- **LLM exploration** of industry categories
- **Frontend categorization** tools
- **Hierarchical reporting** and analytics
- **Future expansion** of industry coverage

The system is designed to be maintainable, scalable, and user-friendly while providing the structured data needed for AI agents and business intelligence applications.
