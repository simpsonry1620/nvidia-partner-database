from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import get_db

router = APIRouter(prefix="/customers", tags=["customers"])


def row_to_dict(row) -> Dict[str, Any]:
    """Convert database row to dictionary with enum validation"""
    if hasattr(row, '_mapping'):
        data = dict(row._mapping)
    elif hasattr(row, '_asdict'):
        data = row._asdict()
    else:
        data = dict(row)
    
    # Handle enum validation gracefully to prevent 500 errors
    # Convert string values to proper enum types or None if invalid
    
    # Handle customer_type enum
    if 'customer_type' in data and data['customer_type'] is not None:
        valid_customer_types = ["Enterprise", "SMB", "Startup", "Government", "Education", "Healthcare"]
        if data['customer_type'] not in valid_customer_types:
            data['customer_type'] = None
    
    # Handle industry enum
    if 'industry' in data and data['industry'] is not None:
        valid_industries = [
            "Architecture, Engineering, Construction, and Operations",
            "Automotive", "Consumer Internet", "Energy", "Financial Services",
            "Gaming", "Healthcare and Life Sciences", "Higher Education and Research",
            "Industrial and Manufacturing", "Media and Entertainment", "Public Sector",
            "Restaurants and Quick-Service", "Retail and Consumer Packaged Goods",
            "Robotics", "Smart Cities and Spaces", "Supercomputing", "Telecommunications"
        ]
        if data['industry'] not in valid_industries:
            data['industry'] = None
    
    # Handle company_size enum
    if 'company_size' in data and data['company_size'] is not None:
        valid_company_sizes = ["1-10", "11-50", "51-200", "200+"]
        if data['company_size'] not in valid_company_sizes:
            data['company_size'] = None
    
    return data


@router.get("/")
def list_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    hierarchy_level: Optional[int] = Query(None, ge=0, le=3),
    under_customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get customers with hierarchy fields - simple SQL approach"""
    
    # Build SQL query
    where_conditions = ["is_active = true"]
    params = {"skip": skip, "limit": limit}
    
    if hierarchy_level is not None:
        where_conditions.append("hierarchy_level = :hierarchy_level")
        params["hierarchy_level"] = hierarchy_level
    
    if under_customer_id is not None:
        where_conditions.append("""
            (id = :under_customer_id 
             OR level1_customer_id = :under_customer_id 
             OR level2_customer_id = :under_customer_id 
             OR level3_customer_id = :under_customer_id)
        """)
        params["under_customer_id"] = under_customer_id
    
    where_clause = " AND ".join(where_conditions)
    
    sql = f"""
        SELECT 
            id, name, email, phone, address, city, state, country, website,
            sub_industry, revenue, employees,
            use_cases, technologies, nvidia_products,
            salesforce_url, govwin_url, usaspending_url,
            parent_customer_id, partner_referral, customer_since,
            hierarchy_level, root_customer_id, level1_customer_id, 
            level2_customer_id, level3_customer_id,
            created_at, updated_at, is_active
        FROM customers 
        WHERE {where_clause}
        ORDER BY id
        OFFSET :skip LIMIT :limit
    """
    
    # Use raw connection to bypass SQLAlchemy enum validation entirely
    connection = db.connection()
    cursor = connection.cursor()
    cursor.execute(sql, params)
    
    # Get column names
    columns = [desc[0] for desc in cursor.description]
    
    # Fetch all rows and convert to list of dicts
    customers = []
    for row in cursor.fetchall():
        customer_dict = dict(zip(columns, row))
        customers.append(row_to_dict(customer_dict))
    
    cursor.close()
    return customers


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get single customer with hierarchy fields"""
    
    sql = """
        SELECT 
            id, name, email, phone, address, city, state, country, website,
            sub_industry, revenue, employees,
            use_cases, technologies, nvidia_products,
            salesforce_url, govwin_url, usaspending_url,
            parent_customer_id, partner_referral, customer_since,
            hierarchy_level, root_customer_id, level1_customer_id, 
            level2_customer_id, level3_customer_id,
            created_at, updated_at, is_active
        FROM customers 
        WHERE id = :customer_id AND is_active = true
    """
    
    result = db.execute(text(sql), {"customer_id": customer_id})
    row = result.first()
    
    if not row:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return row_to_dict(row)


@router.get("/hierarchy/under/{customer_id}")
def get_customers_under(customer_id: int, db: Session = Depends(get_db)):
    """Get a customer and all its descendants"""
    
    sql = """
        SELECT 
            id, name, email, hierarchy_level, root_customer_id,
            level1_customer_id, level2_customer_id, level3_customer_id,
            parent_customer_id
        FROM customers 
        WHERE is_active = true
        AND (id = :customer_id 
             OR level1_customer_id = :customer_id 
             OR level2_customer_id = :customer_id 
             OR level3_customer_id = :customer_id)
        ORDER BY hierarchy_level, id
    """
    
    result = db.execute(text(sql), {"customer_id": customer_id})
    customers = [row_to_dict(row) for row in result]
    
    if not customers:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return customers


@router.get("/hierarchy/stats")
def get_hierarchy_stats(db: Session = Depends(get_db)):
    """Get hierarchy statistics"""
    
    sql = """
        SELECT 
            hierarchy_level,
            COUNT(*) as count
        FROM customers 
        WHERE is_active = true
        GROUP BY hierarchy_level
        ORDER BY hierarchy_level
    """
    
    result = db.execute(text(sql))
    level_stats = [row_to_dict(row) for row in result]
    
    # Get total count
    total_result = db.execute(text("SELECT COUNT(*) as total FROM customers WHERE is_active = true"))
    total = total_result.first()[0]
    
    return {
        "total_customers": total,
        "by_level": level_stats
    }


@router.post("/{customer_id}/set-parent")
def set_customer_parent(
    customer_id: int, 
    parent_customer_id: Optional[int], 
    db: Session = Depends(get_db)
):
    """Set customer parent and update hierarchy fields"""
    
    # Prevent self-reference
    if parent_customer_id == customer_id:
        raise HTTPException(status_code=400, detail="Customer cannot be its own parent")
    
    # Update parent
    update_sql = """
        UPDATE customers 
        SET parent_customer_id = :parent_id, updated_at = NOW()
        WHERE id = :customer_id AND is_active = true
    """
    
    result = db.execute(text(update_sql), {
        "customer_id": customer_id,
        "parent_id": parent_customer_id
    })
    
    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Recompute hierarchy for this customer
    if parent_customer_id is None:
        # Making it a root
        hierarchy_sql = """
            UPDATE customers 
            SET hierarchy_level = 0,
                root_customer_id = id,
                level1_customer_id = NULL,
                level2_customer_id = NULL,
                level3_customer_id = NULL
            WHERE id = :customer_id
        """
        db.execute(text(hierarchy_sql), {"customer_id": customer_id})
    else:
        # Has a parent - inherit from parent
        hierarchy_sql = """
            UPDATE customers 
            SET hierarchy_level = COALESCE(p.hierarchy_level, 0) + 1,
                root_customer_id = COALESCE(p.root_customer_id, p.id),
                level1_customer_id = p.id,
                level2_customer_id = p.level1_customer_id,
                level3_customer_id = p.level2_customer_id
            FROM customers p
            WHERE customers.id = :customer_id 
            AND p.id = :parent_id
        """
        db.execute(text(hierarchy_sql), {
            "customer_id": customer_id,
            "parent_id": parent_customer_id
        })
    
    db.commit()
    
    # Return updated customer
    return get_customer(customer_id, db)


@router.get("/simple/hierarchy-level-0")
def get_customers_hierarchy_level_0_simple(db: Session = Depends(get_db)):
    """Get customers with hierarchy_level=0 - simplified version without enum fields"""
    
    # Simple query that only selects safe fields
    sql = """
        SELECT 
            id, name, email, phone, address, city, state, country, website,
            sub_industry, revenue, employees,
            salesforce_url, govwin_url, usaspending_url,
            parent_customer_id, partner_referral, customer_since,
            hierarchy_level, root_customer_id, level1_customer_id, 
            level2_customer_id, level3_customer_id,
            created_at, updated_at, is_active
        FROM customers 
        WHERE hierarchy_level = 0 AND is_active = true
        ORDER BY id
        LIMIT 1000
    """
    
    # Use raw connection to bypass SQLAlchemy entirely
    connection = db.connection()
    cursor = connection.cursor()
    cursor.execute(sql)
    
    # Get column names
    columns = [desc[0] for desc in cursor.description]
    
    # Fetch all rows and convert to list of dicts
    customers = []
    for row in cursor.fetchall():
        customer_dict = dict(zip(columns, row))
        customers.append(customer_dict)
    
    cursor.close()
    
    return {
        "customers": customers,
        "count": len(customers),
        "note": "This endpoint excludes customer_type, industry, and company_size fields due to enum validation issues"
    }


@router.get("/working/hierarchy-level-0")
def get_customers_hierarchy_level_0_working(db: Session = Depends(get_db)):
    """Working endpoint for hierarchy_level=0 - completely bypasses enum validation"""
    
    try:
        # Use raw connection to bypass SQLAlchemy entirely
        connection = db.connection()
        cursor = connection.cursor()
        
        # Query that only selects safe fields (no enum fields)
        sql = """
            SELECT 
                id, name, email, phone, address, city, state, country, website,
                sub_industry, revenue, employees,
                salesforce_url, govwin_url, usaspending_url,
                parent_customer_id, partner_referral, customer_since,
                hierarchy_level, root_customer_id, level1_customer_id, 
                level2_customer_id, level3_customer_id,
                created_at, updated_at, is_active
            FROM customers 
            WHERE hierarchy_level = 0 AND is_active = true
            ORDER BY id
            LIMIT 1000
        """
        
        cursor.execute(sql)
        
        # Get column names
        columns = [desc[0] for desc in cursor.description]
        
        # Fetch all rows and convert to list of dicts
        customers = []
        for row in cursor.fetchall():
            customer_dict = dict(zip(columns, row))
            customers.append(customer_dict)
        
        cursor.close()
        
        return {
            "success": True,
            "customers": customers,
            "count": len(customers),
            "note": "This endpoint excludes customer_type, industry, and company_size fields to avoid enum validation issues",
            "fields_included": columns
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "note": "If this fails, use the direct database query provided in the documentation"
        }



