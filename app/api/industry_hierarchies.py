from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.db.database import get_db
from app.models.industry_hierarchy import IndustryHierarchy
from app.api.schemas import (
    IndustryHierarchy as IndustryHierarchySchema,
    IndustryHierarchyCreate,
    IndustryHierarchyUpdate,
    IndustryHierarchyTree,
    IndustryHierarchyPath
)

router = APIRouter(prefix="/industry-hierarchies", tags=["Industry Hierarchies"])


@router.get("/", response_model=List[IndustryHierarchySchema])
async def get_industry_hierarchies(
    level: Optional[int] = Query(None, description="Filter by hierarchy level (0-5)"),
    parent_id: Optional[int] = Query(None, description="Filter by parent ID"),
    root_id: Optional[int] = Query(None, description="Filter by root ID"),
    is_active: bool = Query(True, description="Filter by active status"),
    db: Session = Depends(get_db)
):
    """
    Get industry hierarchies with optional filtering.
    
    This endpoint enables:
    - LLM exploration of industry categories
    - Frontend categorization tools
    - Hierarchical reporting and analytics
    
    Examples:
    - GET /?level=0 - Get all top-level industries
    - GET /?parent_id=1 - Get children of a specific parent
    - GET /?root_id=15 - Get all nodes under US Public Sector
    """
    query = db.query(IndustryHierarchy).filter(IndustryHierarchy.is_active == is_active)
    
    if level is not None:
        query = query.filter(IndustryHierarchy.level == level)
    
    if parent_id is not None:
        query = query.filter(IndustryHierarchy.parent_id == parent_id)
    
    if root_id is not None:
        query = query.filter(IndustryHierarchy.root_id == root_id)
    
    # Order by level, then sort_order, then name
    query = query.order_by(IndustryHierarchy.level, IndustryHierarchy.sort_order, IndustryHierarchy.name)
    
    return query.all()


@router.get("/tree", response_model=List[IndustryHierarchyTree])
async def get_industry_hierarchy_tree(
    root_id: Optional[int] = Query(None, description="Root ID to build tree from (default: all Level 0)"),
    max_depth: int = Query(5, description="Maximum depth to include in tree"),
    db: Session = Depends(get_db)
):
    """
    Get industry hierarchy as a nested tree structure.
    
    This is ideal for frontend tree displays and LLM exploration of complete hierarchies.
    """
    if root_id:
        # Get specific tree starting from root_id
        root = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.id == root_id, IndustryHierarchy.is_active == True)
        ).first()
        if not root:
            raise HTTPException(status_code=404, detail="Root hierarchy not found")
        
        return [_build_tree_node(root, db, max_depth)]
    else:
        # Get all Level 0 hierarchies with their trees
        roots = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.level == 0, IndustryHierarchy.is_active == True)
        ).order_by(IndustryHierarchy.sort_order, IndustryHierarchy.name).all()
        
        return [_build_tree_node(root, db, max_depth) for root in roots]


@router.get("/search", response_model=List[IndustryHierarchyPath])
async def search_industry_hierarchies(
    q: str = Query(..., description="Search term for hierarchy names and descriptions"),
    level: Optional[int] = Query(None, description="Filter by hierarchy level"),
    db: Session = Depends(get_db)
):
    """
    Search industry hierarchies by name or description.
    
    This endpoint is designed for LLM exploration to find relevant industry categories.
    Returns complete paths from root to matching nodes.
    """
    search_term = f"%{q}%"
    
    query = db.query(IndustryHierarchy).filter(
        and_(
            IndustryHierarchy.is_active == True,
            or_(
                IndustryHierarchy.name.ilike(search_term),
                IndustryHierarchy.description.ilike(search_term)
            )
        )
    )
    
    if level is not None:
        query = query.filter(IndustryHierarchy.level == level)
    
    hierarchies = query.all()
    
    # Build paths for each result
    paths = []
    for hierarchy in hierarchies:
        path = _build_hierarchy_path(hierarchy, db)
        if path:
            paths.append(path)
    
    return paths


@router.get("/us-public-sector", response_model=IndustryHierarchyTree)
async def get_us_public_sector_tree(db: Session = Depends(get_db)):
    """
    Get the complete US Public Sector hierarchy tree.
    
    This is a specialized endpoint for the detailed US Public Sector breakdown
    that was specifically requested.
    """
    # Find US Public Sector root
    us_public_sector = db.query(IndustryHierarchy).filter(
        and_(
            IndustryHierarchy.name == "US Public Sector",
            IndustryHierarchy.level == 0,
            IndustryHierarchy.is_active == True
        )
    ).first()
    
    if not us_public_sector:
        raise HTTPException(status_code=404, detail="US Public Sector hierarchy not found")
    
    return _build_tree_node(us_public_sector, db, max_depth=5)


@router.get("/{hierarchy_id}", response_model=IndustryHierarchySchema)
async def get_industry_hierarchy(hierarchy_id: int, db: Session = Depends(get_db)):
    """Get a specific industry hierarchy by ID."""
    hierarchy = db.query(IndustryHierarchy).filter(
        and_(IndustryHierarchy.id == hierarchy_id, IndustryHierarchy.is_active == True)
    ).first()
    
    if not hierarchy:
        raise HTTPException(status_code=404, detail="Industry hierarchy not found")
    
    return hierarchy


@router.post("/", response_model=IndustryHierarchySchema)
async def create_industry_hierarchy(
    hierarchy: IndustryHierarchyCreate,
    db: Session = Depends(get_db)
):
    """Create a new industry hierarchy node."""
    # Validate parent exists if specified
    if hierarchy.parent_id:
        parent = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.id == hierarchy.parent_id, IndustryHierarchy.is_active == True)
        ).first()
        if not parent:
            raise HTTPException(status_code=400, detail="Parent hierarchy not found")
        
        # Set level based on parent
        hierarchy.level = parent.level + 1
        hierarchy.level_name = f"Level {hierarchy.level}"
    
    # Create hierarchy
    db_hierarchy = IndustryHierarchy(**hierarchy.dict())
    db.add(db_hierarchy)
    db.commit()
    db.refresh(db_hierarchy)
    
    # Update ancestor tracking
    _update_ancestor_tracking(db_hierarchy, db)
    
    return db_hierarchy


@router.put("/{hierarchy_id}", response_model=IndustryHierarchySchema)
async def update_industry_hierarchy(
    hierarchy_id: int,
    hierarchy_update: IndustryHierarchyUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing industry hierarchy."""
    db_hierarchy = db.query(IndustryHierarchy).filter(
        and_(IndustryHierarchy.id == hierarchy_id, IndustryHierarchy.is_active == True)
    ).first()
    
    if not db_hierarchy:
        raise HTTPException(status_code=404, detail="Industry hierarchy not found")
    
    # Update fields
    for field, value in hierarchy_update.dict(exclude_unset=True).items():
        setattr(db_hierarchy, field, value)
    
    db.commit()
    db.refresh(db_hierarchy)
    
    # Update ancestor tracking if parent changed
    if hierarchy_update.parent_id is not None:
        _update_ancestor_tracking(db_hierarchy, db)
    
    return db_hierarchy


@router.delete("/{hierarchy_id}")
async def delete_industry_hierarchy(hierarchy_id: int, db: Session = Depends(get_db)):
    """Soft delete an industry hierarchy (sets is_active to False)."""
    db_hierarchy = db.query(IndustryHierarchy).filter(
        and_(IndustryHierarchy.id == hierarchy_id, IndustryHierarchy.is_active == True)
    ).first()
    
    if not db_hierarchy:
        raise HTTPException(status_code=404, detail="Industry hierarchy not found")
    
    # Check if it has children
    children = db.query(IndustryHierarchy).filter(
        and_(IndustryHierarchy.parent_id == hierarchy_id, IndustryHierarchy.is_active == True)
    ).count()
    
    if children > 0:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete hierarchy with active children. Delete children first or reassign them."
        )
    
    # Soft delete
    db_hierarchy.is_active = False
    db.commit()
    
    return {"message": "Industry hierarchy deleted successfully"}


# Helper functions
def _build_tree_node(hierarchy: IndustryHierarchy, db: Session, max_depth: int, current_depth: int = 0) -> IndustryHierarchyTree:
    """Recursively build a tree node with children."""
    if current_depth >= max_depth:
        return IndustryHierarchyTree(**hierarchy.__dict__, children=[])
    
    children = db.query(IndustryHierarchy).filter(
        and_(
            IndustryHierarchy.parent_id == hierarchy.id,
            IndustryHierarchy.is_active == True
        )
    ).order_by(IndustryHierarchy.sort_order, IndustryHierarchy.name).all()
    
    tree_children = [
        _build_tree_node(child, db, max_depth, current_depth + 1) 
        for child in children
    ]
    
    return IndustryHierarchyTree(**hierarchy.__dict__, children=tree_children)


def _build_hierarchy_path(hierarchy: IndustryHierarchy, db: Session) -> Optional[IndustryHierarchyPath]:
    """Build a complete path from root to a hierarchy node."""
    path_parts = []
    current = hierarchy
    
    # Build path from current node up to root
    while current:
        path_parts.insert(0, current.name)
        if current.parent_id:
            current = db.query(IndustryHierarchy).filter(
                and_(IndustryHierarchy.id == current.parent_id, IndustryHierarchy.is_active == True)
            ).first()
        else:
            break
    
    if not path_parts:
        return None
    
    # Count children
    children_count = db.query(IndustryHierarchy).filter(
        and_(IndustryHierarchy.parent_id == hierarchy.id, IndustryHierarchy.is_active == True)
    ).count()
    
    return IndustryHierarchyPath(
        id=hierarchy.id,
        name=hierarchy.name,
        level=hierarchy.level,
        level_name=hierarchy.level_name,
        full_path=" > ".join(path_parts),
        children_count=children_count
    )


def _update_ancestor_tracking(hierarchy: IndustryHierarchy, db: Session):
    """Update ancestor tracking columns for fast reporting."""
    if hierarchy.parent_id:
        parent = db.query(IndustryHierarchy).filter(IndustryHierarchy.id == hierarchy.parent_id).first()
        if parent:
            hierarchy.root_id = parent.root_id or parent.id
            hierarchy.level1_id = parent.id if parent.level == 0 else parent.level1_id
            hierarchy.level2_id = parent.id if parent.level == 1 else parent.level2_id
            hierarchy.level3_id = parent.id if parent.level == 2 else parent.level3_id
            hierarchy.level4_id = parent.id if parent.level == 3 else parent.level4_id
    else:
        # Root node
        hierarchy.root_id = hierarchy.id
        hierarchy.level1_id = None
        hierarchy.level2_id = None
        hierarchy.level3_id = None
        hierarchy.level4_id = None
    
    db.commit()
