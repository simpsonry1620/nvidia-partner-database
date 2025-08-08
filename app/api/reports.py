from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.db.database import get_db
from app.models.report import Report
from app.models.enums import ReportType
from app.api.schemas import (
    Report as ReportSchema,
    ReportCreate,
    ReportUpdate,
)

router = APIRouter(tags=["reports"])


@router.post("/reports/", response_model=ReportSchema, status_code=status.HTTP_201_CREATED)
def create_report(
    report: ReportCreate,
    db: Session = Depends(get_db)
):
    """Create a new report type"""
    # Check if report name already exists
    db_report = db.query(Report).filter(Report.name == report.name).first()
    if db_report:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Report name already exists"
        )
    
    db_report = Report(**report.dict())
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    return db_report


@router.get("/reports/", response_model=List[ReportSchema])
def list_reports(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    report_type: Optional[ReportType] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all reports with optional filtering"""
    query = db.query(Report)
    
    if active_only:
        query = query.filter(Report.is_active == True)
    
    if report_type:
        query = query.filter(Report.report_type == report_type)
    
    if category:
        query = query.filter(Report.category == category)
    
    reports = query.offset(skip).limit(limit).all()
    return reports


@router.get("/reports/{report_id}", response_model=ReportSchema)
def get_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Get report by ID"""
    report = db.query(Report).filter(
        and_(Report.id == report_id, Report.is_active == True)
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    return report


@router.put("/reports/{report_id}", response_model=ReportSchema)
def update_report(
    report_id: int,
    report_update: ReportUpdate,
    db: Session = Depends(get_db)
):
    """Update report"""
    report = db.query(Report).filter(
        and_(Report.id == report_id, Report.is_active == True)
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Check if name is being changed and if it's already taken
    if report_update.name and report_update.name != report.name:
        existing_report = db.query(Report).filter(
            Report.name == report_update.name
        ).first()
        if existing_report:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Report name already exists"
            )
    
    # Update fields
    update_data = report_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(report, field, value)
    
    db.commit()
    db.refresh(report)
    return report


@router.delete("/reports/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_report(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete report"""
    report = db.query(Report).filter(
        and_(Report.id == report_id, Report.is_active == True)
    ).first()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    report.is_active = False
    db.commit()


@router.get("/reports/types/", response_model=List[str])
def get_report_types():
    """Get all available report types"""
    return [report_type.value for report_type in ReportType]


@router.get("/reports/categories/", response_model=List[str])
def get_report_categories(db: Session = Depends(get_db)):
    """Get all distinct report categories"""
    categories = db.query(Report.category).filter(
        and_(Report.category.isnot(None), Report.is_active == True)
    ).distinct().all()
    
    return [category[0] for category in categories if category[0]]


@router.get("/reports/{report_id}/stats")
def get_report_stats(
    report_id: int,
    db: Session = Depends(get_db)
):
    """Get statistics for a report"""
    from app.models.subscription import Subscription
    
    report = db.query(Report).filter(
        and_(Report.id == report_id, Report.is_active == True)
    ).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Count active subscriptions
    active_subscriptions = db.query(Subscription).filter(
        and_(
            Subscription.report_id == report_id,
            Subscription.is_active == True,
            Subscription.status == "ACTIVE"
        )
    ).count()
    
    # Count total subscriptions (including inactive)
    total_subscriptions = db.query(Subscription).filter(
        Subscription.report_id == report_id
    ).count()
    
    return {
        "report_id": report_id,
        "name": report.name,
        "report_type": report.report_type,
        "category": report.category,
        "active_subscriptions": active_subscriptions,
        "total_subscriptions": total_subscriptions,
        "max_subscribers": report.max_subscribers,
        "estimated_generation_time": report.estimated_generation_time,
        "requires_special_permission": report.requires_special_permission,
    }
