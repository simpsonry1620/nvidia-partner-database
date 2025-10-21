from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, String
import numpy as np

from app.db.database import get_db
from app.models.customer import Customer
from app.models.customer_alias import CustomerAlias
from app.api.schemas import CustomerCreate, CustomerUpdate, Customer as CustomerSchema, VectorSearchRequest, VectorSearchResponse

router = APIRouter(prefix="/customers", tags=["customers"])





def _compute_hierarchy_fields_for_node(db: Session, node: Customer) -> None:
    """Compute and set hierarchy fields for a single node based on its current parent relation."""
    if node.parent_customer_id is None:
        # Root node
        # Ensure we have an id for root assignment
        if node.id is None:
            db.flush()
        node.hierarchy_level = 0
        node.root_customer_id = node.id
        node.level1_customer_id = None
        node.level2_customer_id = None
        node.level3_customer_id = None
        return

    # Has a parent
    parent: Customer = db.query(Customer).filter(Customer.id == node.parent_customer_id).first()
    if not parent:
        # Orphaned reference; treat as root
        if node.id is None:
            db.flush()
        node.hierarchy_level = 0
        node.root_customer_id = node.id
        node.level1_customer_id = None
        node.level2_customer_id = None
        node.level3_customer_id = None
        return

    # Ensure parent has hierarchy computed (in case of legacy rows)
    if parent.root_customer_id is None:
        _compute_hierarchy_fields_for_node(db, parent)

    node.hierarchy_level = (parent.hierarchy_level or 0) + 1
    node.root_customer_id = parent.root_customer_id or parent.id
    node.level1_customer_id = parent.id
    node.level2_customer_id = parent.level1_customer_id
    node.level3_customer_id = parent.level2_customer_id


def _recompute_subtree(db: Session, root_node: Customer) -> None:
    """Recompute hierarchy fields for root_node and all descendants. Uses iterative BFS to avoid recursion limits."""
    _compute_hierarchy_fields_for_node(db, root_node)
    queue: List[Customer] = [root_node]
    while queue:
        current = queue.pop(0)
        # Get children of current
        children = db.query(Customer).filter(Customer.parent_customer_id == current.id).all()
        for child in children:
            # Child inherits based on current
            child.hierarchy_level = (current.hierarchy_level or 0) + 1
            child.root_customer_id = current.root_customer_id or current.id
            child.level1_customer_id = current.id
            child.level2_customer_id = current.level1_customer_id
            child.level3_customer_id = current.level2_customer_id
            queue.append(child)


@router.post("/", response_model=CustomerSchema)
def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer with computed hierarchy fields."""
    db_customer = Customer(**customer.dict())
    db.add(db_customer)
    # Flush to assign an ID so we can set root_customer_id for roots
    db.flush()
    _compute_hierarchy_fields_for_node(db, db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


@router.get("/stats/hierarchy")
def get_hierarchy_info(db: Session = Depends(get_db)):
    """Get hierarchy statistics and verify setup."""
    total_customers = db.query(Customer).filter(Customer.is_active == True).count()
    
    # Count by hierarchy level
    level_counts = {}
    for level in range(4):
        count = db.query(Customer).filter(
            Customer.is_active == True,
            Customer.hierarchy_level == level
        ).count()
        level_counts[f"level_{level}"] = count
    
    # Sample customers with hierarchy info
    sample = db.query(Customer).filter(Customer.is_active == True).limit(5).all()
    
    return {
        "total_customers": total_customers,
        "level_distribution": level_counts,
        "sample_customers": [
            {
                "id": c.id,
                "name": c.name,
                "parent_customer_id": c.parent_customer_id,
                "hierarchy_level": c.hierarchy_level,
                "root_customer_id": c.root_customer_id,
                "level1_customer_id": c.level1_customer_id
            } for c in sample
        ]
    }


@router.get("/")
def get_customers(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    customer_type: Optional[str] = None,
    industry: Optional[str] = None,
    country: Optional[str] = None,
    hierarchy_level: Optional[int] = Query(None, ge=0, le=3),
    under_customer_id: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """Get all customers with hierarchy info and optional filtering"""
    # Build WHERE conditions
    conditions = ["c.is_active = true"]
    params = {"skip": skip, "limit": limit}
    
    if customer_type:
        conditions.append("c.customer_type = :customer_type")
        params["customer_type"] = customer_type
        
    if industry:
        conditions.append("c.industry = :industry")
        params["industry"] = industry
        
    if country:
        conditions.append("c.country = :country")
        params["country"] = country
        
    if hierarchy_level is not None:
        conditions.append("COALESCE(c.hierarchy_level, 0) = :hierarchy_level")
        params["hierarchy_level"] = hierarchy_level
        
    if under_customer_id is not None:
        conditions.append("""(c.id = :under_customer_id 
                            OR c.level1_customer_id = :under_customer_id 
                            OR c.level2_customer_id = :under_customer_id 
                            OR c.level3_customer_id = :under_customer_id)""")
        params["under_customer_id"] = under_customer_id
    
    where_clause = " AND ".join(conditions)
    
    # Use raw SQL to get hierarchy fields
    sql = f"""
        SELECT c.*, 
               COALESCE(c.hierarchy_level, 0) as hierarchy_level,
               c.root_customer_id,
               c.level1_customer_id,
               c.level2_customer_id,
               c.level3_customer_id
        FROM customers c 
        WHERE {where_clause}
        ORDER BY c.id
        OFFSET :skip LIMIT :limit
    """
    
    results = db.execute(sql, params).fetchall()
    return [dict(row._mapping) for row in results]


@router.get("/under/{ancestor_id}", response_model=List[CustomerSchema])
def list_customers_under(ancestor_id: int, db: Session = Depends(get_db)):
    """List a customer and all descendants within 3 levels using denormalized hierarchy columns."""
    results = db.query(Customer).filter(
        Customer.is_active == True,
        (Customer.id == ancestor_id)
        | (Customer.level1_customer_id == ancestor_id)
        | (Customer.level2_customer_id == ancestor_id)
        | (Customer.level3_customer_id == ancestor_id)
    ).all()
    return results


@router.get("/search/by-name", response_model=List[CustomerSchema])
def search_customers_by_name(
    q: str = Query(..., min_length=1),
    include_aliases: bool = Query(True),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Search for customers by name, canonical_name, or aliases.
    
    Search order:
    1. customer.name (exact and partial match)
    2. customer.canonical_name (exact and partial match)
    3. customer_aliases.alias_name (if include_aliases=true)
    
    All searches are case-insensitive.
    """
    search_term = f"%{q}%"
    
    if include_aliases:
        # Search across name, canonical_name, and aliases
        # Get customers matching name or canonical_name
        customers = db.query(Customer).filter(
            Customer.is_active == True,
            (func.lower(Customer.name).like(func.lower(search_term)) |
             func.lower(Customer.canonical_name).like(func.lower(search_term)))
        ).offset(skip).limit(limit).all()
        
        # Also search by aliases - get customer IDs that match aliases
        alias_matches = db.query(CustomerAlias.customer_id).distinct().filter(
            CustomerAlias.is_active == True,
            func.lower(CustomerAlias.alias_name).like(func.lower(search_term))
        ).all()
        
        alias_customer_ids = [match[0] for match in alias_matches]
        
        if alias_customer_ids:
            # Get customers by alias matches, excluding those already found
            existing_ids = {c.id for c in customers}
            additional_customers = db.query(Customer).filter(
                Customer.id.in_(alias_customer_ids),
                Customer.id.notin_(existing_ids),
                Customer.is_active == True
            ).offset(skip).limit(limit).all()
            
            customers = customers + additional_customers
    else:
        # Search only in name and canonical_name
        customers = db.query(Customer).filter(
            Customer.is_active == True,
            (func.lower(Customer.name).like(func.lower(search_term)) |
             func.lower(Customer.canonical_name).like(func.lower(search_term)))
        ).offset(skip).limit(limit).all()
    
    return customers


@router.get("/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get a specific customer by ID with hierarchy info"""
    # Get customer with hierarchy data via raw SQL
    result = db.execute(
        """
        SELECT c.*, 
               COALESCE(c.hierarchy_level, 0) as hierarchy_level,
               c.root_customer_id,
               c.level1_customer_id,
               c.level2_customer_id,
               c.level3_customer_id
        FROM customers c 
        WHERE c.id = :customer_id AND c.is_active = true
        """,
        {"customer_id": customer_id}
    ).first()
    
    if not result:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Convert to dict and return
    return dict(result._mapping)


@router.put("/{customer_id}", response_model=CustomerSchema)
def update_customer(customer_id: int, customer_update: CustomerUpdate, db: Session = Depends(get_db)):
    """Update a customer and maintain hierarchy fields. Cascades to descendants if parent changes."""
    db_customer = db.query(Customer).filter(Customer.id == customer_id, Customer.is_active == True).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    update_data = customer_update.dict(exclude_unset=True)
    parent_changed = False
    if "parent_customer_id" in update_data and update_data["parent_customer_id"] != db_customer.parent_customer_id:
        parent_changed = True

    for field, value in update_data.items():
        setattr(db_customer, field, value)

    if parent_changed:
        _recompute_subtree(db, db_customer)
    else:
        # Still ensure current node has hierarchy fields initialized
        _compute_hierarchy_fields_for_node(db, db_customer)

    db.commit()
    db.refresh(db_customer)
    return db_customer


@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Soft delete a customer"""
    db_customer = db.query(Customer).filter(Customer.id == customer_id, Customer.is_active == True).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_customer.is_active = False
    db.commit()
    return {"message": "Customer deleted successfully"}


@router.post("/search/vector", response_model=VectorSearchResponse)
def search_customers_vector(search_request: VectorSearchRequest, db: Session = Depends(get_db)):
    """Search customers using vector similarity"""
    # This is a placeholder for vector search
    # In a real implementation, you would:
    # 1. Convert the query text to embeddings using an embedding model
    # 2. Use pgvector's similarity functions to find similar customers
    
    # For now, we'll do a simple text search
    query = db.query(Customer).filter(
        Customer.is_active == True,
        func.lower(Customer.name).contains(search_request.query.lower()) |
        func.lower(Customer.use_cases).cast(String).contains(search_request.query.lower()) |
        func.lower(Customer.technologies).cast(String).contains(search_request.query.lower())
    ).limit(search_request.limit)
    
    customers = query.all()
    
    results = []
    for customer in customers:
        results.append({
            "id": customer.id,
            "name": customer.name,
            "email": customer.email,
            "customer_type": customer.customer_type,
            "industry": customer.industry,
            "sub_industry": customer.sub_industry,
            "use_cases": customer.use_cases,
            "technologies": customer.technologies,
            "nvidia_products": customer.nvidia_products,
            "parent_customer_id": customer.parent_customer_id,
            "similarity_score": 0.8  # Placeholder score
        })
    
    return VectorSearchResponse(
        results=results,
        total_found=len(results),
        query=search_request.query
    )


@router.get("/{customer_id}/children", response_model=List[CustomerSchema])
def get_customer_children(customer_id: int, db: Session = Depends(get_db)):
    """Get all sub-customers (children) of a parent customer"""
    parent_customer = db.query(Customer).filter(Customer.id == customer_id, Customer.is_active == True).first()
    if not parent_customer:
        raise HTTPException(status_code=404, detail="Parent customer not found")
    
    children = db.query(Customer).filter(
        Customer.parent_customer_id == customer_id,
        Customer.is_active == True
    ).all()
    
    return children


@router.get("/hierarchy/")
def get_customer_hierarchy(db: Session = Depends(get_db)):
    """Get customer hierarchy showing parent-child relationships"""
    # Get all parent customers (those without a parent)
    parents = db.query(Customer).filter(
        Customer.parent_customer_id.is_(None),
        Customer.is_active == True
    ).all()
    
    hierarchy = []
    for parent in parents:
        # Get children for each parent
        children = db.query(Customer).filter(
            Customer.parent_customer_id == parent.id,
            Customer.is_active == True
        ).all()
        
        hierarchy.append({
            "parent": {
                "id": parent.id,
                "name": parent.name,
                "industry": parent.industry,
                "customer_type": parent.customer_type
            },
            "children": [
                {
                    "id": child.id,
                    "name": child.name,
                    "industry": child.industry,
                    "customer_type": child.customer_type,
                    "sub_industry": child.sub_industry
                } for child in children
            ],
            "total_children": len(children)
        })
    
    return {
        "hierarchy": hierarchy,
        "total_parent_customers": len(parents),
        "total_customers_with_hierarchy": sum(len(h["children"]) + 1 for h in hierarchy)
    }


@router.get("/stats/summary")
def get_customer_stats(db: Session = Depends(get_db)):
    """Get customer statistics"""
    total_customers = db.query(Customer).filter(Customer.is_active == True).count()
    
    # Customer types distribution
    customer_types = db.query(
        Customer.customer_type,
        func.count(Customer.id).label('count')
    ).filter(Customer.is_active == True, Customer.customer_type.isnot(None)).group_by(Customer.customer_type).all()
    
    # Industries distribution
    industries = db.query(
        Customer.industry,
        func.count(Customer.id).label('count')
    ).filter(Customer.is_active == True, Customer.industry.isnot(None)).group_by(Customer.industry).all()
    
    # Countries distribution
    countries = db.query(
        Customer.country,
        func.count(Customer.id).label('count')
    ).filter(Customer.is_active == True, Customer.country.isnot(None)).group_by(Customer.country).all()
    
    # NVIDIA products usage
    nvidia_products = db.query(
        func.unnest(Customer.nvidia_products).label('product'),
        func.count(func.unnest(Customer.nvidia_products)).label('count')
    ).filter(Customer.is_active == True, Customer.nvidia_products.isnot(None)).group_by(
        func.unnest(Customer.nvidia_products)
    ).all()
    
    return {
        "total_customers": total_customers,
        "customer_types": [{"type": ct.customer_type, "count": ct.count} for ct in customer_types],
        "industries": [{"industry": i.industry, "count": i.count} for i in industries],
        "countries": [{"country": c.country, "count": c.count} for c in countries],
        "nvidia_products": [{"product": np.product, "count": np.count} for np in nvidia_products]
    }


@router.post("/admin/recompute-hierarchy")
def recompute_all_hierarchy(db: Session = Depends(get_db)):
    """One-time utility to recompute hierarchy for all customers."""
    # Get all customers without hierarchy data
    customers_needing_update = db.query(Customer).filter(
        Customer.is_active == True,
        Customer.root_customer_id.is_(None)
    ).all()
    
    for customer in customers_needing_update:
        _compute_hierarchy_fields_for_node(db, customer)
    
    db.commit()
    
    return {"updated": len(customers_needing_update)}
