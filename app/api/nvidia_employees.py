from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_

from app.db.database import get_db
from app.models.nvidia_employee import NvidiaEmployee
from app.models.nvidia_employee_assignment import NvidiaEmployeeAssignment
from app.models.partner import Partner
from app.models.enums import TeamRole
from app.api.schemas import (
    NvidiaEmployeeOut, 
    NvidiaEmployeeCreate, 
    NvidiaEmployeeUpdate,
    Partner as PartnerSchema
)


router = APIRouter(tags=["nvidia-employees"])


# List/Search - must come before /{employee_id} to avoid path conflicts
@router.get("/", response_model=List[NvidiaEmployeeOut])
def search_nvidia_employees(
    name: Optional[str] = Query(None, description="Case-insensitive partial name search"),
    active_only: bool = True,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db)
):
    """
    Search NVIDIA employees by name.
    """
    query = db.query(NvidiaEmployee)
    if active_only:
        query = query.filter(NvidiaEmployee.is_active == True)
    if name:
        like = f"%{name.lower()}%"
        query = query.filter(func.lower(NvidiaEmployee.name).like(like))
    employees = query.order_by(NvidiaEmployee.name.asc()).limit(limit).all()
    return employees


# Create
@router.post("/", response_model=NvidiaEmployeeOut, status_code=status.HTTP_201_CREATED)
def create_nvidia_employee(
    employee: NvidiaEmployeeCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new NVIDIA employee.
    """
    # Check for duplicate names (case-insensitive)
    existing = db.query(NvidiaEmployee).filter(
        func.lower(NvidiaEmployee.name) == func.lower(employee.name),
        NvidiaEmployee.is_active == True
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"An active employee with name '{employee.name}' already exists (ID: {existing.id})"
        )
    
    new_employee = NvidiaEmployee(
        name=employee.name,
        title=employee.title,
        organization=employee.organization,
        is_active=True
    )
    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)
    return new_employee


# Get by ID
@router.get("/{employee_id}", response_model=NvidiaEmployeeOut)
def get_nvidia_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a specific NVIDIA employee by ID.
    """
    employee = db.query(NvidiaEmployee).filter(NvidiaEmployee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"NVIDIA Employee with ID {employee_id} not found"
        )
    return employee


# Update
@router.put("/{employee_id}", response_model=NvidiaEmployeeOut)
def update_nvidia_employee(
    employee_id: int,
    employee_update: NvidiaEmployeeUpdate,
    db: Session = Depends(get_db)
):
    """
    Update an existing NVIDIA employee.
    Can update name, title, organization, or is_active status.
    """
    employee = db.query(NvidiaEmployee).filter(NvidiaEmployee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"NVIDIA Employee with ID {employee_id} not found"
        )
    
    # Check for name conflicts if name is being changed
    if employee_update.name and employee_update.name != employee.name:
        existing = db.query(NvidiaEmployee).filter(
            func.lower(NvidiaEmployee.name) == func.lower(employee_update.name),
            NvidiaEmployee.is_active == True,
            NvidiaEmployee.id != employee_id
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"An active employee with name '{employee_update.name}' already exists (ID: {existing.id})"
            )
    
    # Update fields
    update_data = employee_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(employee, field, value)
    
    db.commit()
    db.refresh(employee)
    return employee


# Delete (soft delete)
@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_nvidia_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    """
    Soft delete (deactivate) an NVIDIA employee.
    Sets is_active to False. Also deactivates all their active assignments.
    """
    employee = db.query(NvidiaEmployee).filter(NvidiaEmployee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"NVIDIA Employee with ID {employee_id} not found"
        )
    
    # Deactivate the employee
    employee.is_active = False
    
    # Deactivate all their active assignments
    db.query(NvidiaEmployeeAssignment).filter(
        NvidiaEmployeeAssignment.employee_id == employee_id,
        NvidiaEmployeeAssignment.is_active == True
    ).update({"is_active": False})
    
    db.commit()
    return None


@router.get("/{employee_id}/partners", response_model=List[PartnerSchema])
def get_partners_by_employee(
    employee_id: int,
    roles: Optional[str] = Query("ANY", description="Comma-separated TeamRole values or ANY"),
    active_only: bool = True,
    db: Session = Depends(get_db)
):
    # Build role filter
    role_values: Optional[List[str]] = None
    if roles and roles != "ANY":
        try:
            role_values = [TeamRole[r.strip()].value for r in roles.split(",") if r.strip()]
        except KeyError:
            raise HTTPException(status_code=400, detail="Invalid role specified")

    # Join assignments to partners
    assignment_q = db.query(NvidiaEmployeeAssignment.partner_id).filter(
        NvidiaEmployeeAssignment.employee_id == employee_id,
        NvidiaEmployeeAssignment.partner_id.isnot(None)
    )
    if active_only:
        assignment_q = assignment_q.filter(NvidiaEmployeeAssignment.is_active == True)
    if role_values:
        assignment_q = assignment_q.filter(NvidiaEmployeeAssignment.team_role.in_(role_values))

    partner_ids = [pid for (pid,) in assignment_q.distinct().all() if pid is not None]
    if not partner_ids:
        return []

    partners = db.query(Partner).filter(and_(Partner.id.in_(partner_ids), Partner.is_active == True)).all()
    return partners
