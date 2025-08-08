from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.db.database import get_db
from app.models.account_manager import AccountManager
from app.models.account_manager_partner import AccountManagerPartner
from app.models.account_manager_customer import AccountManagerCustomer
from app.api.schemas import (
    AccountManager as AccountManagerSchema,
    AccountManagerCreate,
    AccountManagerUpdate,
    AccountManagerPartner as AccountManagerPartnerSchema,
    AccountManagerPartnerCreate,
    AccountManagerCustomer as AccountManagerCustomerSchema,
    AccountManagerCustomerCreate,
)

router = APIRouter(tags=["account-managers"])


# Account Manager CRUD Operations
@router.post("/account-managers/", response_model=AccountManagerSchema, status_code=status.HTTP_201_CREATED)
def create_account_manager(
    account_manager: AccountManagerCreate,
    db: Session = Depends(get_db)
):
    """Create a new account manager"""
    # Check if email already exists
    db_account_manager = db.query(AccountManager).filter(AccountManager.email == account_manager.email).first()
    if db_account_manager:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    db_account_manager = AccountManager(**account_manager.dict())
    db.add(db_account_manager)
    db.commit()
    db.refresh(db_account_manager)
    return db_account_manager


@router.get("/account-managers/", response_model=List[AccountManagerSchema])
def list_account_managers(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    """List all account managers"""
    query = db.query(AccountManager)
    if active_only:
        query = query.filter(AccountManager.is_active == True)
    
    account_managers = query.offset(skip).limit(limit).all()
    return account_managers


@router.get("/account-managers/{account_manager_id}", response_model=AccountManagerSchema)
def get_account_manager(
    account_manager_id: int,
    db: Session = Depends(get_db)
):
    """Get account manager by ID"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    return account_manager


@router.put("/account-managers/{account_manager_id}", response_model=AccountManagerSchema)
def update_account_manager(
    account_manager_id: int,
    account_manager_update: AccountManagerUpdate,
    db: Session = Depends(get_db)
):
    """Update account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    # Check if email is being changed and if it's already taken
    if account_manager_update.email and account_manager_update.email != account_manager.email:
        existing_account_manager = db.query(AccountManager).filter(
            AccountManager.email == account_manager_update.email
        ).first()
        if existing_account_manager:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # Update fields
    update_data = account_manager_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(account_manager, field, value)
    
    db.commit()
    db.refresh(account_manager)
    return account_manager


@router.delete("/account-managers/{account_manager_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_account_manager(
    account_manager_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    account_manager.is_active = False
    db.commit()


# Account Manager - Partner Relationships
@router.post("/account-managers/{account_manager_id}/partners", response_model=AccountManagerPartnerSchema, status_code=status.HTTP_201_CREATED)
def assign_partner_to_account_manager(
    account_manager_id: int,
    assignment: AccountManagerPartnerCreate,
    db: Session = Depends(get_db)
):
    """Assign a partner to an account manager"""
    # Verify account manager exists
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    # Check if assignment already exists
    existing_assignment = db.query(AccountManagerPartner).filter(
        and_(
            AccountManagerPartner.account_manager_id == account_manager_id,
            AccountManagerPartner.partner_id == assignment.partner_id,
            AccountManagerPartner.is_active == True
        )
    ).first()
    
    if existing_assignment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Partner already assigned to this account manager"
        )
    
    # Override the account_manager_id from the URL
    assignment_data = assignment.dict()
    assignment_data['account_manager_id'] = account_manager_id
    
    db_assignment = AccountManagerPartner(**assignment_data)
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment


@router.get("/account-managers/{account_manager_id}/partners", response_model=List[AccountManagerPartnerSchema])
def get_account_manager_partners(
    account_manager_id: int,
    db: Session = Depends(get_db)
):
    """Get all partners assigned to an account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    assignments = db.query(AccountManagerPartner).filter(
        and_(
            AccountManagerPartner.account_manager_id == account_manager_id,
            AccountManagerPartner.is_active == True
        )
    ).all()
    
    return assignments


# Account Manager - Customer Relationships
@router.post("/account-managers/{account_manager_id}/customers", response_model=AccountManagerCustomerSchema, status_code=status.HTTP_201_CREATED)
def assign_customer_to_account_manager(
    account_manager_id: int,
    assignment: AccountManagerCustomerCreate,
    db: Session = Depends(get_db)
):
    """Assign a customer to an account manager"""
    # Verify account manager exists
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    # Check if assignment already exists
    existing_assignment = db.query(AccountManagerCustomer).filter(
        and_(
            AccountManagerCustomer.account_manager_id == account_manager_id,
            AccountManagerCustomer.customer_id == assignment.customer_id,
            AccountManagerCustomer.is_active == True
        )
    ).first()
    
    if existing_assignment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Customer already assigned to this account manager"
        )
    
    # Override the account_manager_id from the URL
    assignment_data = assignment.dict()
    assignment_data['account_manager_id'] = account_manager_id
    
    db_assignment = AccountManagerCustomer(**assignment_data)
    db.add(db_assignment)
    db.commit()
    db.refresh(db_assignment)
    return db_assignment


@router.get("/account-managers/{account_manager_id}/customers", response_model=List[AccountManagerCustomerSchema])
def get_account_manager_customers(
    account_manager_id: int,
    db: Session = Depends(get_db)
):
    """Get all customers assigned to an account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    assignments = db.query(AccountManagerCustomer).filter(
        and_(
            AccountManagerCustomer.account_manager_id == account_manager_id,
            AccountManagerCustomer.is_active == True
        )
    ).all()
    
    return assignments


# Account Manager Statistics
@router.get("/account-managers/{account_manager_id}/stats")
def get_account_manager_stats(
    account_manager_id: int,
    db: Session = Depends(get_db)
):
    """Get statistics for an account manager"""
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    partner_count = db.query(AccountManagerPartner).filter(
        and_(
            AccountManagerPartner.account_manager_id == account_manager_id,
            AccountManagerPartner.is_active == True
        )
    ).count()
    
    customer_count = db.query(AccountManagerCustomer).filter(
        and_(
            AccountManagerCustomer.account_manager_id == account_manager_id,
            AccountManagerCustomer.is_active == True
        )
    ).count()
    
    return {
        "account_manager_id": account_manager_id,
        "name": account_manager.name,
        "role": account_manager.role,
        "territory": account_manager.territory,
        "partners_managed": partner_count,
        "customers_managed": customer_count,
        "total_partners_managed": account_manager.total_partners_managed,
        "total_customers_managed": account_manager.total_customers_managed,
    }
