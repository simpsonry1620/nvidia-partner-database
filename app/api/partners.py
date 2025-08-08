from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
import numpy as np

from app.db.database import get_db
from app.models.partner import Partner
from app.api.schemas import PartnerCreate, PartnerUpdate, Partner as PartnerSchema, VectorSearchRequest, VectorSearchResponse

router = APIRouter(prefix="/partners", tags=["partners"])


@router.post("/", response_model=PartnerSchema)
def create_partner(partner: PartnerCreate, db: Session = Depends(get_db)):
    """Create a new partner"""
    # Check if email already exists
    existing_partner = db.query(Partner).filter(Partner.email == partner.email).first()
    if existing_partner:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_partner = Partner(**partner.dict())
    db.add(db_partner)
    db.commit()
    db.refresh(db_partner)
    return db_partner


@router.get("/", response_model=List[PartnerSchema])
def get_partners(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    partner_type: Optional[str] = None,
    partner_tier: Optional[str] = None,
    country: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all partners with optional filtering"""
    query = db.query(Partner).filter(Partner.is_active == True)
    
    if partner_type:
        query = query.filter(Partner.partner_type == partner_type)
    if partner_tier:
        query = query.filter(Partner.partner_tier == partner_tier)
    if country:
        query = query.filter(Partner.country == country)
    
    partners = query.offset(skip).limit(limit).all()
    return partners


@router.get("/{partner_id}", response_model=PartnerSchema)
def get_partner(partner_id: int, db: Session = Depends(get_db)):
    """Get a specific partner by ID"""
    partner = db.query(Partner).filter(Partner.id == partner_id, Partner.is_active == True).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    return partner


@router.put("/{partner_id}", response_model=PartnerSchema)
def update_partner(partner_id: int, partner_update: PartnerUpdate, db: Session = Depends(get_db)):
    """Update a partner"""
    db_partner = db.query(Partner).filter(Partner.id == partner_id, Partner.is_active == True).first()
    if not db_partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    update_data = partner_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_partner, field, value)
    
    db.commit()
    db.refresh(db_partner)
    return db_partner


@router.delete("/{partner_id}")
def delete_partner(partner_id: int, db: Session = Depends(get_db)):
    """Soft delete a partner"""
    db_partner = db.query(Partner).filter(Partner.id == partner_id, Partner.is_active == True).first()
    if not db_partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    db_partner.is_active = False
    db.commit()
    return {"message": "Partner deleted successfully"}


@router.post("/search/vector", response_model=VectorSearchResponse)
def search_partners_vector(search_request: VectorSearchRequest, db: Session = Depends(get_db)):
    """Search partners using vector similarity"""
    # This is a placeholder for vector search
    # In a real implementation, you would:
    # 1. Convert the query text to embeddings using an embedding model
    # 2. Use pgvector's similarity functions to find similar partners
    
    # For now, we'll do a simple text search
    query = db.query(Partner).filter(
        Partner.is_active == True,
        func.lower(Partner.name).contains(search_request.query.lower()) |
        func.lower(Partner.company_name).contains(search_request.query.lower()) |
        func.lower(Partner.specializations).cast(String).contains(search_request.query.lower())
    ).limit(search_request.limit)
    
    partners = query.all()
    
    results = []
    for partner in partners:
        results.append({
            "id": partner.id,
            "name": partner.name,
            "company_name": partner.company_name,
            "email": partner.email,
            "partner_type": partner.partner_type,
            "partner_tier": partner.partner_tier,
            "specializations": partner.specializations,
            "similarity_score": 0.8  # Placeholder score
        })
    
    return VectorSearchResponse(
        results=results,
        total_found=len(results),
        query=search_request.query
    )


@router.get("/stats/summary")
def get_partner_stats(db: Session = Depends(get_db)):
    """Get partner statistics"""
    total_partners = db.query(Partner).filter(Partner.is_active == True).count()
    
    # Partner types distribution
    partner_types = db.query(
        Partner.partner_type,
        func.count(Partner.id).label('count')
    ).filter(Partner.is_active == True, Partner.partner_type.isnot(None)).group_by(Partner.partner_type).all()
    
    # Partner tiers distribution
    partner_tiers = db.query(
        Partner.partner_tier,
        func.count(Partner.id).label('count')
    ).filter(Partner.is_active == True, Partner.partner_tier.isnot(None)).group_by(Partner.partner_tier).all()
    
    # Countries distribution
    countries = db.query(
        Partner.country,
        func.count(Partner.id).label('count')
    ).filter(Partner.is_active == True, Partner.country.isnot(None)).group_by(Partner.country).all()
    
    return {
        "total_partners": total_partners,
        "partner_types": [{"type": pt.partner_type, "count": pt.count} for pt in partner_types],
        "partner_tiers": [{"tier": pt.partner_tier, "count": pt.count} for pt in partner_tiers],
        "countries": [{"country": c.country, "count": c.count} for c in countries]
    }
