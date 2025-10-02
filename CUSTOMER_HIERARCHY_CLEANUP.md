# Customer Hierarchy Cleanup Script

## Problem Description

The customer hierarchy system has denormalized fields (`root_customer_id`, `level1_customer_id`, `level2_customer_id`, `level3_customer_id`) that should be automatically maintained based on the `parent_customer_id` relationship. However, some customers have `parent_customer_id` set but missing or incorrect hierarchy fields.

**Example Problem:**
- Customer has `parent_customer_id = 123` 
- But `root_customer_id` is `NULL` or incorrect
- But `level1_customer_id` is `NULL` or incorrect
- This breaks hierarchy reporting and analytics

## Solution

The cleanup script (`scripts/cleanup_customer_hierarchy.py`) fixes these inconsistencies by:

1. **Analyzing** all customers to identify hierarchy problems
2. **Fixing** hierarchy fields based on parent relationships
3. **Validating** that all hierarchies are now consistent
4. **Reporting** comprehensive statistics

## Usage

### 1. Dry Run (Recommended First)
```bash
# Analyze problems without making changes
python scripts/cleanup_customer_hierarchy.py --dry-run

# With verbose output to see details
python scripts/cleanup_customer_hierarchy.py --dry-run --verbose
```

### 2. Live Execution
```bash
# Apply fixes to the database
python scripts/cleanup_customer_hierarchy.py

# With verbose output
python scripts/cleanup_customer_hierarchy.py --verbose
```

## What It Fixes

### Root Customers (parent_customer_id = NULL)
- Sets `hierarchy_level = 0`
- Sets `root_customer_id = customer.id`
- Sets `level1_customer_id = NULL`
- Sets `level2_customer_id = NULL`
- Sets `level3_customer_id = NULL`

### Child Customers (parent_customer_id != NULL)
- Sets `hierarchy_level = parent.hierarchy_level + 1`
- Sets `root_customer_id = parent.root_customer_id`
- Sets `level1_customer_id = parent.id`
- Sets `level2_customer_id = parent.level1_customer_id`
- Sets `level3_customer_id = parent.level2_customer_id`

### Orphaned References
- Customers with `parent_customer_id` pointing to non-existent customers
- These are converted to root customers

## Safety Features

- **Dry Run Mode**: Shows what would be changed without making changes
- **Validation**: Re-checks all customers after fixes to ensure consistency
- **Error Handling**: Rolls back changes if errors occur
- **Comprehensive Reporting**: Shows detailed statistics and problems found

## Example Output

```
🚀 Starting Customer Hierarchy Cleanup
Mode: DRY RUN
============================================================
🔍 Analyzing customer hierarchy...
Found 15 customers with hierarchy problems

🔧 Analyzing customer hierarchies...
Processing customer 1234: Example Customer
Processing customer 5678: Another Customer

🔍 Dry run completed - no changes made

============================================================
📊 HIERARCHY CLEANUP STATISTICS
============================================================
Total customers analyzed: 150
Root customers: 25
Customers with parents: 125
Customers with hierarchy problems: 15
Orphaned parent references: 2
Customers fixed: 0
Errors encountered: 0

🔍 Problems found: 15
🔧 Fixes applied: 0

🎉 Hierarchy cleanup completed successfully!
💡 Run without --dry-run to apply the fixes
```

## Running in Docker Environment

Since this is a Docker-based environment, you'll need to run the script inside the app container:

```bash
# Dry run
docker exec -it nvidia-partner-app python scripts/cleanup_customer_hierarchy.py --dry-run --verbose

# Live execution
docker exec -it nvidia-partner-app python scripts/cleanup_customer_hierarchy.py --verbose
```

## Backup Recommendation

Before running the live cleanup, consider backing up the database:

```bash
docker exec nvidia-partner-postgres pg_dump -U postgres nvidia_partner_db > backup_before_cleanup.sql
```

## Integration with Existing Code

The script uses the same hierarchy computation logic as the existing API endpoints:
- `_compute_hierarchy_fields_for_node()` from `app/api/customers.py`
- Same validation rules as the migration in `alembic/versions/2025_08_08_add_customer_hierarchy_denorm.py`

This ensures consistency with the existing codebase.
