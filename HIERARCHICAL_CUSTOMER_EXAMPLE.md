# 🏢 Hierarchical Customer Structure Example

## 📋 **Use Case: US Navy Customer Hierarchy**

### **Parent Customer: US Navy**
```sql
INSERT INTO customers (
    id, name, company_name, email, customer_type, industry, 
    annual_revenue, employee_count, company_size, is_active
) VALUES (
    1, 'John Smith', 'US Navy', 'john.smith@navy.mil', 
    'Government', 'Public Sector', 
    50000.0, 350000, '200+', true
);
```

### **Sub-Customers: Naval Bases**
```sql
-- San Diego Naval Base
INSERT INTO customers (
    id, name, company_name, email, customer_type, industry, 
    parent_customer_id, annual_revenue, employee_count, company_size, is_active
) VALUES (
    2, 'Mike Johnson', 'San Diego Naval Base', 'mike.johnson@navy.mil',
    'Government', 'Public Sector',
    1, 5000.0, 25000, '200+', true
);

-- Pearl Harbor Naval Base  
INSERT INTO customers (
    id, name, company_name, email, customer_type, industry,
    parent_customer_id, annual_revenue, employee_count, company_size, is_active
) VALUES (
    3, 'Sarah Wilson', 'Pearl Harbor Naval Base', 'sarah.wilson@navy.mil',
    'Government', 'Public Sector', 
    1, 3000.0, 15000, '200+', true
);

-- Norfolk Naval Base
INSERT INTO customers (
    id, name, company_name, email, customer_type, industry,
    parent_customer_id, annual_revenue, employee_count, company_size, is_active
) VALUES (
    4, 'David Brown', 'Norfolk Naval Base', 'david.brown@navy.mil',
    'Government', 'Public Sector',
    1, 4000.0, 20000, '200+', true
);
```

## 🔍 **Query Examples**

### **1. Find All Sub-Customers of US Navy**
```sql
SELECT c.* 
FROM customers c 
WHERE c.parent_customer_id = 1;
```

**Result:**
- San Diego Naval Base
- Pearl Harbor Naval Base  
- Norfolk Naval Base

### **2. Get Parent Customer for San Diego Naval Base**
```sql
SELECT p.* 
FROM customers c
JOIN customers p ON c.parent_customer_id = p.id
WHERE c.id = 2;
```

**Result:**
- US Navy (parent customer)

### **3. Aggregate Revenue Across All Naval Bases**
```sql
SELECT 
    p.company_name as parent_company,
    COUNT(c.id) as sub_customer_count,
    SUM(c.annual_revenue) as total_revenue,
    SUM(c.employee_count) as total_employees
FROM customers p
LEFT JOIN customers c ON p.id = c.parent_customer_id
WHERE p.id = 1
GROUP BY p.id, p.company_name;
```

**Result:**
- Parent: US Navy
- Sub-customers: 3
- Total Revenue: $12,000M
- Total Employees: 60,000

### **4. Industry Analysis - All Public Sector Customers**
```sql
SELECT 
    COALESCE(p.company_name, c.company_name) as organization,
    c.industry,
    COUNT(c.id) as location_count,
    SUM(c.annual_revenue) as total_revenue
FROM customers c
LEFT JOIN customers p ON c.parent_customer_id = p.id
WHERE c.industry = 'Public Sector'
GROUP BY COALESCE(p.company_name, c.company_name), c.industry
ORDER BY total_revenue DESC;
```

**Result:**
- US Navy: 3 locations, $12,000M revenue
- Department of Defense: 1 location, $8,000M revenue
- State of California: 2 locations, $5,000M revenue

## 📊 **Analytics Benefits**

### **1. Market Penetration Analysis**
```sql
-- How many government organizations do we serve?
SELECT 
    COUNT(DISTINCT COALESCE(p.id, c.id)) as unique_organizations,
    COUNT(c.id) as total_locations
FROM customers c
LEFT JOIN customers p ON c.parent_customer_id = p.id
WHERE c.industry = 'Public Sector';
```

### **2. Revenue Rollup by Organization**
```sql
-- Total revenue by parent organization
SELECT 
    COALESCE(p.company_name, c.company_name) as organization,
    SUM(c.annual_revenue) as total_revenue,
    COUNT(c.id) as location_count
FROM customers c
LEFT JOIN customers p ON c.parent_customer_id = p.id
WHERE c.is_active = true
GROUP BY COALESCE(p.company_name, c.company_name)
ORDER BY total_revenue DESC;
```

### **3. Technology Adoption Across Organizations**
```sql
-- Software usage across entire organizations
SELECT 
    COALESCE(p.company_name, c.company_name) as organization,
    cs.usage_level,
    COUNT(DISTINCT cs.software_id) as software_count
FROM customers c
LEFT JOIN customers p ON c.parent_customer_id = p.id
JOIN customer_software cs ON c.id = cs.customer_id
WHERE cs.is_active = true
GROUP BY COALESCE(p.company_name, c.company_name), cs.usage_level;
```

## 🏗️ **Other Hierarchical Examples**

### **Enterprise: Microsoft**
```sql
-- Parent: Microsoft
INSERT INTO customers (id, name, company_name, customer_type, industry) 
VALUES (10, 'Satya Nadella', 'Microsoft', 'Enterprise', 'Consumer Internet');

-- Sub-customers: Divisions
INSERT INTO customers (id, name, company_name, parent_customer_id, customer_type, industry)
VALUES 
(11, 'Scott Guthrie', 'Microsoft Azure', 10, 'Enterprise', 'Consumer Internet'),
(12, 'Jared Spataro', 'Microsoft Office', 10, 'Enterprise', 'Consumer Internet'),
(13, 'Panos Panay', 'Microsoft Windows', 10, 'Enterprise', 'Consumer Internet');
```

### **Healthcare: Mayo Clinic**
```sql
-- Parent: Mayo Clinic
INSERT INTO customers (id, name, company_name, customer_type, industry)
VALUES (20, 'Gianrico Farrugia', 'Mayo Clinic', 'Healthcare', 'Healthcare and Life Sciences');

-- Sub-customers: Locations
INSERT INTO customers (id, name, company_name, parent_customer_id, customer_type, industry)
VALUES 
(21, 'Dr. John Noseworthy', 'Mayo Clinic Rochester', 20, 'Healthcare', 'Healthcare and Life Sciences'),
(22, 'Dr. Wyatt Decker', 'Mayo Clinic Jacksonville', 20, 'Healthcare', 'Healthcare and Life Sciences'),
(23, 'Dr. Richard Gray', 'Mayo Clinic Phoenix', 20, 'Healthcare', 'Healthcare and Life Sciences');
```

## ✅ **Benefits of This Approach**

1. **Flexible Hierarchy**: Supports unlimited nesting levels
2. **Data Integrity**: Foreign key constraints ensure valid relationships
3. **Analytics Ready**: Easy aggregation and rollup queries
4. **Search Friendly**: Can search at both individual and organizational levels
5. **Industry Tracking**: Sub-customers inherit industry classification from parent
6. **Revenue Attribution**: Can track revenue at both location and organizational levels

## 🎯 **Implementation Notes**

- **Self-referencing foreign key**: `parent_customer_id` references `customers.id`
- **Optional field**: Not all customers need a parent
- **SQLAlchemy relationship**: `parent_customer` and `sub_customers` properties
- **Analytics inheritance**: Sub-customers can inherit industry classification from parent
- **Flexible queries**: Can query at individual or organizational level

*This structure perfectly supports your use case of attributing San Diego Naval Base to US Navy while maintaining all customer data in the same database for industry queries.*
