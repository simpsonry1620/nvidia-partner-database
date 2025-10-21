from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.db.database import get_db
from app.models.customer_alias import CustomerAlias
from app.models.customer import Customer
from app.api.schemas import (
    CustomerAlias as CustomerAliasSchema,
    CustomerAliasCreate,
    CustomerAliasUpdate
)

router = APIRouter(prefix="/customer-aliases", tags=["customer-aliases"])


@router.get("/", response_model=List[CustomerAliasSchema])
def list_aliases(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all customer aliases with pagination."""
    aliases = db.query(CustomerAlias).filter(CustomerAlias.is_active == True).offset(skip).limit(limit).all()
    return aliases


@router.get("/{alias_id}", response_model=CustomerAliasSchema)
def get_alias(alias_id: int, db: Session = Depends(get_db)):
    """Get a specific customer alias by ID."""
    alias = db.query(CustomerAlias).filter(CustomerAlias.id == alias_id).first()
    if not alias:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alias not found")
    return alias


@router.post("/", response_model=CustomerAliasSchema, status_code=status.HTTP_201_CREATED)
def create_alias(alias: CustomerAliasCreate, db: Session = Depends(get_db)):
    """Create a new customer alias."""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == alias.customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    # Check for duplicate alias (same customer_id, alias_name) - case-insensitive
    existing_alias = db.query(CustomerAlias).filter(
        CustomerAlias.customer_id == alias.customer_id,
        func.lower(CustomerAlias.alias_name) == func.lower(alias.alias_name),
        CustomerAlias.is_active == True
    ).first()
    
    if existing_alias:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active alias with this name already exists for this customer"
        )
    
    # If setting as primary, unset any other primary aliases for this customer
    if alias.is_primary:
        db.query(CustomerAlias).filter(
            CustomerAlias.customer_id == alias.customer_id,
            CustomerAlias.is_primary == True,
            CustomerAlias.is_active == True
        ).update({CustomerAlias.is_primary: False})
    
    db_alias = CustomerAlias(**alias.dict())
    db.add(db_alias)
    db.commit()
    db.refresh(db_alias)
    return db_alias


@router.put("/{alias_id}", response_model=CustomerAliasSchema)
def update_alias(alias_id: int, alias_update: CustomerAliasUpdate, db: Session = Depends(get_db)):
    """Update a customer alias."""
    db_alias = db.query(CustomerAlias).filter(CustomerAlias.id == alias_id).first()
    if not db_alias:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alias not found")
    
    # If updating alias_name, check for duplicates
    if alias_update.alias_name is not None and alias_update.alias_name.lower() != db_alias.alias_name.lower():
        existing_alias = db.query(CustomerAlias).filter(
            CustomerAlias.customer_id == db_alias.customer_id,
            func.lower(CustomerAlias.alias_name) == func.lower(alias_update.alias_name),
            CustomerAlias.id != alias_id,
            CustomerAlias.is_active == True
        ).first()
        
        if existing_alias:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="An active alias with this name already exists for this customer"
            )
    
    # If setting as primary, unset any other primary aliases for this customer
    if alias_update.is_primary is True:
        db.query(CustomerAlias).filter(
            CustomerAlias.customer_id == db_alias.customer_id,
            CustomerAlias.id != alias_id,
            CustomerAlias.is_primary == True,
            CustomerAlias.is_active == True
        ).update({CustomerAlias.is_primary: False})
    
    # Update only provided fields
    update_data = alias_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_alias, field, value)
    
    db.commit()
    db.refresh(db_alias)
    return db_alias


@router.delete("/{alias_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_alias(alias_id: int, db: Session = Depends(get_db)):
    """Delete a customer alias (soft delete via is_active=False)."""
    db_alias = db.query(CustomerAlias).filter(CustomerAlias.id == alias_id).first()
    if not db_alias:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alias not found")
    
    db_alias.is_active = False
    db.commit()
    return None


@router.get("/search/by-name", response_model=List[CustomerAliasSchema])
def search_aliases_by_name(
    q: str = Query(..., min_length=1),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Search for customer aliases by name (case-insensitive)."""
    search_term = f"%{q}%"
    aliases = db.query(CustomerAlias).filter(
        func.lower(CustomerAlias.alias_name).like(func.lower(search_term)),
        CustomerAlias.is_active == True
    ).offset(skip).limit(limit).all()
    return aliases


@router.get("/customer/{customer_id}", response_model=List[CustomerAliasSchema])
def list_customer_aliases(
    customer_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """List all aliases for a specific customer."""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    aliases = db.query(CustomerAlias).filter(
        CustomerAlias.customer_id == customer_id,
        CustomerAlias.is_active == True
    ).offset(skip).limit(limit).all()
    return aliases


@router.post("/customer/{customer_id}", response_model=CustomerAliasSchema, status_code=status.HTTP_201_CREATED)
def add_alias_to_customer(
    customer_id: int,
    alias: CustomerAliasCreate,
    db: Session = Depends(get_db)
):
    """Add an alias to a specific customer."""
    # Verify customer exists
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Customer not found")
    
    # Verify customer_id in request body matches the path parameter
    if alias.customer_id != customer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer ID in request body must match the path parameter"
        )
    
    # Check for duplicate alias
    existing_alias = db.query(CustomerAlias).filter(
        CustomerAlias.customer_id == customer_id,
        func.lower(CustomerAlias.alias_name) == func.lower(alias.alias_name),
        CustomerAlias.is_active == True
    ).first()
    
    if existing_alias:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An active alias with this name already exists for this customer"
        )
    
    # If setting as primary, unset any other primary aliases
    if alias.is_primary:
        db.query(CustomerAlias).filter(
            CustomerAlias.customer_id == customer_id,
            CustomerAlias.is_primary == True,
            CustomerAlias.is_active == True
        ).update({CustomerAlias.is_primary: False})
    
    db_alias = CustomerAlias(**alias.dict())
    db.add(db_alias)
    db.commit()
    db.refresh(db_alias)
    return db_alias
