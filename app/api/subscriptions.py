from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime, timedelta

from app.db.database import get_db
from app.models.subscription import Subscription
from app.models.account_manager import AccountManager
from app.models.report import Report
from app.models.enums import SubscriptionFrequency, SubscriptionStatus
from app.api.schemas import (
    Subscription as SubscriptionSchema,
    SubscriptionCreate,
    SubscriptionUpdate,
)

router = APIRouter(tags=["subscriptions"])


def calculate_next_generation_date(frequency: SubscriptionFrequency, last_date: datetime = None) -> datetime:
    """Calculate the next generation date based on frequency"""
    base_date = last_date or datetime.utcnow()
    
    if frequency == SubscriptionFrequency.DAILY:
        return base_date + timedelta(days=1)
    elif frequency == SubscriptionFrequency.WEEKLY:
        return base_date + timedelta(weeks=1)
    elif frequency == SubscriptionFrequency.MONTHLY:
        return base_date + timedelta(days=30)  # Approximate
    elif frequency == SubscriptionFrequency.QUARTERLY:
        return base_date + timedelta(days=90)  # Approximate
    elif frequency == SubscriptionFrequency.YEARLY:
        return base_date + timedelta(days=365)  # Approximate
    else:  # ON_DEMAND
        return None


@router.post("/subscriptions/", response_model=SubscriptionSchema, status_code=status.HTTP_201_CREATED)
def create_subscription(
    subscription: SubscriptionCreate,
    db: Session = Depends(get_db)
):
    """Create a new subscription"""
    # Verify account manager exists
    account_manager = db.query(AccountManager).filter(
        and_(AccountManager.id == subscription.account_manager_id, AccountManager.is_active == True)
    ).first()
    if not account_manager:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account manager not found"
        )
    
    # Verify report exists
    report = db.query(Report).filter(
        and_(Report.id == subscription.report_id, Report.is_active == True)
    ).first()
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found"
        )
    
    # Check if subscription already exists
    existing_subscription = db.query(Subscription).filter(
        and_(
            Subscription.account_manager_id == subscription.account_manager_id,
            Subscription.report_id == subscription.report_id,
            Subscription.is_active == True
        )
    ).first()
    
    if existing_subscription:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subscription already exists for this account manager and report"
        )
    
    # Check max subscribers limit
    if report.max_subscribers:
        current_subscribers = db.query(Subscription).filter(
            and_(
                Subscription.report_id == subscription.report_id,
                Subscription.is_active == True,
                Subscription.status == SubscriptionStatus.ACTIVE
            )
        ).count()
        
        if current_subscribers >= report.max_subscribers:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Maximum number of subscribers ({report.max_subscribers}) reached for this report"
            )
    
    # Create subscription
    subscription_data = subscription.dict()
    subscription_data['next_generation_date'] = calculate_next_generation_date(subscription.frequency)
    
    db_subscription = Subscription(**subscription_data)
    db.add(db_subscription)
    db.commit()
    db.refresh(db_subscription)
    return db_subscription


@router.get("/subscriptions/", response_model=List[SubscriptionSchema])
def list_subscriptions(
    skip: int = 0,
    limit: int = 100,
    active_only: bool = True,
    account_manager_id: Optional[int] = None,
    report_id: Optional[int] = None,
    status_filter: Optional[SubscriptionStatus] = None,
    frequency: Optional[SubscriptionFrequency] = None,
    db: Session = Depends(get_db)
):
    """List all subscriptions with optional filtering"""
    query = db.query(Subscription)
    
    if active_only:
        query = query.filter(Subscription.is_active == True)
    
    if account_manager_id:
        query = query.filter(Subscription.account_manager_id == account_manager_id)
    
    if report_id:
        query = query.filter(Subscription.report_id == report_id)
    
    if status_filter:
        query = query.filter(Subscription.status == status_filter)
    
    if frequency:
        query = query.filter(Subscription.frequency == frequency)
    
    subscriptions = query.offset(skip).limit(limit).all()
    return subscriptions


@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionSchema)
def get_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    """Get subscription by ID"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    return subscription


@router.put("/subscriptions/{subscription_id}", response_model=SubscriptionSchema)
def update_subscription(
    subscription_id: int,
    subscription_update: SubscriptionUpdate,
    db: Session = Depends(get_db)
):
    """Update subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    # Update fields
    update_data = subscription_update.dict(exclude_unset=True)
    
    # If frequency is being updated, recalculate next generation date
    if 'frequency' in update_data:
        update_data['next_generation_date'] = calculate_next_generation_date(
            update_data['frequency'], 
            subscription.last_generated_date
        )
    
    for field, value in update_data.items():
        setattr(subscription, field, value)
    
    db.commit()
    db.refresh(subscription)
    return subscription


@router.delete("/subscriptions/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    subscription.is_active = False
    subscription.status = SubscriptionStatus.CANCELLED
    db.commit()


@router.post("/subscriptions/{subscription_id}/pause", response_model=SubscriptionSchema)
def pause_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    """Pause an active subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    if subscription.status != SubscriptionStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only pause active subscriptions"
        )
    
    subscription.status = SubscriptionStatus.PAUSED
    db.commit()
    db.refresh(subscription)
    return subscription


@router.post("/subscriptions/{subscription_id}/resume", response_model=SubscriptionSchema)
def resume_subscription(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    """Resume a paused subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    if subscription.status != SubscriptionStatus.PAUSED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only resume paused subscriptions"
        )
    
    subscription.status = SubscriptionStatus.ACTIVE
    subscription.next_generation_date = calculate_next_generation_date(
        subscription.frequency, 
        subscription.last_generated_date
    )
    db.commit()
    db.refresh(subscription)
    return subscription


@router.get("/subscriptions/{subscription_id}/filters")
def get_subscription_filters(
    subscription_id: int,
    db: Session = Depends(get_db)
):
    """Get all filter criteria for a subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    return {
        "subscription_id": subscription_id,
        "partner_filters": subscription.partner_filters,
        "customer_filters": subscription.customer_filters,
        "competency_filters": subscription.competency_filters,
        "software_filters": subscription.software_filters,
        "geographic_filters": subscription.geographic_filters,
        "custom_filters": subscription.custom_filters,
    }


@router.put("/subscriptions/{subscription_id}/filters")
def update_subscription_filters(
    subscription_id: int,
    filters: Dict[str, Any],
    db: Session = Depends(get_db)
):
    """Update filter criteria for a subscription"""
    subscription = db.query(Subscription).filter(
        and_(Subscription.id == subscription_id, Subscription.is_active == True)
    ).first()
    
    if not subscription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Subscription not found"
        )
    
    # Update specific filter fields
    if 'partner_filters' in filters:
        subscription.partner_filters = filters['partner_filters']
    if 'customer_filters' in filters:
        subscription.customer_filters = filters['customer_filters']
    if 'competency_filters' in filters:
        subscription.competency_filters = filters['competency_filters']
    if 'software_filters' in filters:
        subscription.software_filters = filters['software_filters']
    if 'geographic_filters' in filters:
        subscription.geographic_filters = filters['geographic_filters']
    if 'custom_filters' in filters:
        subscription.custom_filters = filters['custom_filters']
    
    db.commit()
    db.refresh(subscription)
    
    return {
        "subscription_id": subscription_id,
        "message": "Filters updated successfully",
        "partner_filters": subscription.partner_filters,
        "customer_filters": subscription.customer_filters,
        "competency_filters": subscription.competency_filters,
        "software_filters": subscription.software_filters,
        "geographic_filters": subscription.geographic_filters,
        "custom_filters": subscription.custom_filters,
    }


@router.get("/subscriptions/stats/summary")
def get_subscription_stats(db: Session = Depends(get_db)):
    """Get overall subscription statistics"""
    total_subscriptions = db.query(Subscription).filter(Subscription.is_active == True).count()
    
    active_subscriptions = db.query(Subscription).filter(
        and_(
            Subscription.is_active == True,
            Subscription.status == SubscriptionStatus.ACTIVE
        )
    ).count()
    
    paused_subscriptions = db.query(Subscription).filter(
        and_(
            Subscription.is_active == True,
            Subscription.status == SubscriptionStatus.PAUSED
        )
    ).count()
    
    # Get frequency distribution
    frequency_stats = db.query(
        Subscription.frequency,
        func.count(Subscription.id).label('count')
    ).filter(
        and_(
            Subscription.is_active == True,
            Subscription.status == SubscriptionStatus.ACTIVE
        )
    ).group_by(Subscription.frequency).all()
    
    frequency_distribution = {freq.value: 0 for freq in SubscriptionFrequency}
    for freq, count in frequency_stats:
        frequency_distribution[freq.value] = count
    
    return {
        "total_subscriptions": total_subscriptions,
        "active_subscriptions": active_subscriptions,
        "paused_subscriptions": paused_subscriptions,
        "cancelled_subscriptions": total_subscriptions - active_subscriptions - paused_subscriptions,
        "frequency_distribution": frequency_distribution,
    }
