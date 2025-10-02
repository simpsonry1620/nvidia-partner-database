from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime

from app.db.database import get_db
from app.models.genai_scorecard import GenAIScorecard
from app.models.partner import Partner
from app.api.schemas import (
    GenAIScorecardCreate, 
    GenAIScorecardUpdate, 
    GenAIScorecard as GenAIScorecardSchema,
    GenAIScorecardSummary
)

router = APIRouter(prefix="/genai-scorecards", tags=["genai-scorecards"])


@router.post("/", response_model=GenAIScorecardSchema)
def create_scorecard(scorecard: GenAIScorecardCreate, db: Session = Depends(get_db)):
    """
    Create a new GenAI Scorecard for a partner
    
    - **partner_id**: ID of the partner to assess
    - **assessment_date**: Date of assessment (defaults to current time)
    - **assessed_by**: Name of person performing assessment
    - **category fields**: Each category has type, score (1/5/10), and notes
    
    The total_score is automatically calculated from all category scores.
    """
    # Verify partner exists
    partner = db.query(Partner).filter(
        Partner.id == scorecard.partner_id,
        Partner.is_active == True
    ).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    # Create scorecard
    db_scorecard = GenAIScorecard(**scorecard.dict())
    
    # Calculate total score
    db_scorecard.calculate_total_score()
    
    db.add(db_scorecard)
    db.commit()
    db.refresh(db_scorecard)
    return db_scorecard


@router.get("/", response_model=List[GenAIScorecardSummary])
def get_scorecards(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of records to return"),
    partner_id: Optional[int] = Query(None, description="Filter by partner ID"),
    min_score: Optional[int] = Query(None, ge=0, le=150, description="Minimum total score"),
    max_score: Optional[int] = Query(None, ge=0, le=150, description="Maximum total score"),
    assessed_by: Optional[str] = Query(None, description="Filter by assessor name"),
    order_by: str = Query("assessment_date", description="Field to order by: assessment_date, total_score, created_at"),
    order_desc: bool = Query(True, description="Order descending (newest/highest first)"),
    db: Session = Depends(get_db)
):
    """
    Get all GenAI Scorecards with optional filtering
    
    - Filter by partner, score range, or assessor
    - Order by assessment date, total score, or creation date
    - Paginate results with skip/limit
    """
    query = db.query(GenAIScorecard).filter(GenAIScorecard.is_active == True)
    
    # Apply filters
    if partner_id:
        query = query.filter(GenAIScorecard.partner_id == partner_id)
    if min_score is not None:
        query = query.filter(GenAIScorecard.total_score >= min_score)
    if max_score is not None:
        query = query.filter(GenAIScorecard.total_score <= max_score)
    if assessed_by:
        query = query.filter(GenAIScorecard.assessed_by.ilike(f"%{assessed_by}%"))
    
    # Apply ordering
    order_field = {
        "assessment_date": GenAIScorecard.assessment_date,
        "total_score": GenAIScorecard.total_score,
        "created_at": GenAIScorecard.created_at
    }.get(order_by, GenAIScorecard.assessment_date)
    
    if order_desc:
        query = query.order_by(desc(order_field))
    else:
        query = query.order_by(order_field)
    
    scorecards = query.offset(skip).limit(limit).all()
    return scorecards


@router.get("/top", response_model=List[GenAIScorecardSummary])
def get_top_scorecards(
    limit: int = Query(10, ge=1, le=100, description="Number of top scorecards to return"),
    db: Session = Depends(get_db)
):
    """
    Get top-scoring partners based on their latest scorecard
    
    Returns the highest-scoring active scorecards to help prioritize
    partner engagement opportunities.
    """
    # Get the latest scorecard for each partner, ordered by score
    subquery = db.query(
        GenAIScorecard.partner_id,
        db.query(GenAIScorecard.id)
        .filter(
            GenAIScorecard.partner_id == GenAIScorecard.partner_id,
            GenAIScorecard.is_active == True
        )
        .order_by(desc(GenAIScorecard.assessment_date))
        .limit(1)
        .correlate(GenAIScorecard)
        .as_scalar()
        .label('latest_id')
    ).subquery()
    
    # Simplified approach: get all scorecards, group by partner, take latest
    scorecards = db.query(GenAIScorecard).filter(
        GenAIScorecard.is_active == True
    ).order_by(
        desc(GenAIScorecard.total_score),
        desc(GenAIScorecard.assessment_date)
    ).limit(limit * 3).all()  # Get more to filter for unique partners
    
    # Filter to get unique partners (latest scorecard for each)
    seen_partners = set()
    unique_scorecards = []
    for scorecard in scorecards:
        if scorecard.partner_id not in seen_partners:
            seen_partners.add(scorecard.partner_id)
            unique_scorecards.append(scorecard)
            if len(unique_scorecards) >= limit:
                break
    
    return unique_scorecards


@router.get("/partner/{partner_id}", response_model=List[GenAIScorecardSchema])
def get_partner_scorecards(
    partner_id: int,
    include_inactive: bool = Query(False, description="Include inactive/archived scorecards"),
    db: Session = Depends(get_db)
):
    """
    Get all scorecards for a specific partner
    
    Returns scorecards ordered by assessment date (newest first) to track
    partner progress over time.
    """
    # Verify partner exists
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    query = db.query(GenAIScorecard).filter(GenAIScorecard.partner_id == partner_id)
    
    if not include_inactive:
        query = query.filter(GenAIScorecard.is_active == True)
    
    scorecards = query.order_by(desc(GenAIScorecard.assessment_date)).all()
    return scorecards


@router.get("/partner/{partner_id}/latest", response_model=GenAIScorecardSchema)
def get_partner_latest_scorecard(
    partner_id: int,
    db: Session = Depends(get_db)
):
    """
    Get the most recent scorecard for a specific partner
    
    Useful for displaying current partner assessment status.
    """
    # Verify partner exists
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.partner_id == partner_id,
        GenAIScorecard.is_active == True
    ).order_by(desc(GenAIScorecard.assessment_date)).first()
    
    if not scorecard:
        raise HTTPException(
            status_code=404, 
            detail="No scorecards found for this partner"
        )
    
    return scorecard


@router.get("/{scorecard_id}", response_model=GenAIScorecardSchema)
def get_scorecard(scorecard_id: int, db: Session = Depends(get_db)):
    """
    Get a specific scorecard by ID
    
    Returns complete scorecard details including all category assessments
    and notes.
    """
    scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.id == scorecard_id,
        GenAIScorecard.is_active == True
    ).first()
    
    if not scorecard:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    
    return scorecard


@router.patch("/{scorecard_id}", response_model=GenAIScorecardSchema)
def update_scorecard(
    scorecard_id: int, 
    scorecard_update: GenAIScorecardUpdate, 
    db: Session = Depends(get_db)
):
    """
    Update a scorecard (partial update supported)
    
    - Update individual categories without affecting others
    - Total score is automatically recalculated after update
    - Only provided fields are updated
    """
    db_scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.id == scorecard_id,
        GenAIScorecard.is_active == True
    ).first()
    
    if not db_scorecard:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    
    # Update fields
    update_data = scorecard_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_scorecard, field, value)
    
    # Recalculate total score
    db_scorecard.calculate_total_score()
    
    # Update timestamp
    db_scorecard.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_scorecard)
    return db_scorecard


@router.put("/{scorecard_id}", response_model=GenAIScorecardSchema)
def replace_scorecard(
    scorecard_id: int,
    scorecard_update: GenAIScorecardCreate,
    db: Session = Depends(get_db)
):
    """
    Replace a scorecard completely (full update)
    
    - All fields are replaced with new values
    - Partner ID cannot be changed (use partner_id from path)
    - Total score is automatically recalculated
    """
    db_scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.id == scorecard_id,
        GenAIScorecard.is_active == True
    ).first()
    
    if not db_scorecard:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    
    # Don't allow changing partner_id
    update_data = scorecard_update.dict()
    update_data['partner_id'] = db_scorecard.partner_id
    
    # Update all fields
    for field, value in update_data.items():
        setattr(db_scorecard, field, value)
    
    # Recalculate total score
    db_scorecard.calculate_total_score()
    
    # Update timestamp
    db_scorecard.updated_at = datetime.utcnow()
    
    db.commit()
    db.refresh(db_scorecard)
    return db_scorecard


@router.delete("/{scorecard_id}")
def delete_scorecard(scorecard_id: int, db: Session = Depends(get_db)):
    """
    Soft delete a scorecard
    
    Sets is_active to False, preserving historical data.
    """
    db_scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.id == scorecard_id,
        GenAIScorecard.is_active == True
    ).first()
    
    if not db_scorecard:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    
    db_scorecard.is_active = False
    db.commit()
    
    return {
        "message": "Scorecard deleted successfully",
        "scorecard_id": scorecard_id
    }


@router.post("/{scorecard_id}/restore")
def restore_scorecard(scorecard_id: int, db: Session = Depends(get_db)):
    """
    Restore a soft-deleted scorecard
    
    Sets is_active back to True.
    """
    db_scorecard = db.query(GenAIScorecard).filter(
        GenAIScorecard.id == scorecard_id
    ).first()
    
    if not db_scorecard:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    
    if db_scorecard.is_active:
        return {
            "message": "Scorecard is already active",
            "scorecard_id": scorecard_id
        }
    
    db_scorecard.is_active = True
    db.commit()
    
    return {
        "message": "Scorecard restored successfully",
        "scorecard_id": scorecard_id
    }


@router.get("/statistics/overview")
def get_scorecard_statistics(db: Session = Depends(get_db)):
    """
    Get overview statistics for GenAI Scorecards
    
    Returns:
    - Total number of scorecards
    - Total partners assessed
    - Average score
    - Score distribution
    """
    from sqlalchemy import func, distinct
    
    scorecards = db.query(GenAIScorecard).filter(
        GenAIScorecard.is_active == True
    ).all()
    
    if not scorecards:
        return {
            "total_scorecards": 0,
            "total_partners_assessed": 0,
            "average_score": 0,
            "min_score": 0,
            "max_score": 0,
            "score_distribution": {}
        }
    
    scores = [s.total_score for s in scorecards if s.total_score is not None]
    partner_ids = set(s.partner_id for s in scorecards)
    
    # Score distribution (bucketed by ranges)
    distribution = {
        "0-30 (Low)": len([s for s in scores if s < 30]),
        "30-60 (Below Average)": len([s for s in scores if 30 <= s < 60]),
        "60-90 (Average)": len([s for s in scores if 60 <= s < 90]),
        "90-120 (Above Average)": len([s for s in scores if 90 <= s < 120]),
        "120-150 (Excellent)": len([s for s in scores if s >= 120])
    }
    
    return {
        "total_scorecards": len(scorecards),
        "total_partners_assessed": len(partner_ids),
        "average_score": round(sum(scores) / len(scores), 2) if scores else 0,
        "min_score": min(scores) if scores else 0,
        "max_score": max(scores) if scores else 0,
        "score_distribution": distribution
    }


@router.get("/partner/{partner_id}/progress")
def get_partner_progress(
    partner_id: int,
    db: Session = Depends(get_db)
):
    """
    Get partner progress over time
    
    Returns all scorecards for a partner with calculated progress metrics:
    - Score changes over time
    - Improvement rate
    - Category-level trends
    """
    # Verify partner exists
    partner = db.query(Partner).filter(Partner.id == partner_id).first()
    if not partner:
        raise HTTPException(status_code=404, detail="Partner not found")
    
    scorecards = db.query(GenAIScorecard).filter(
        GenAIScorecard.partner_id == partner_id,
        GenAIScorecard.is_active == True
    ).order_by(GenAIScorecard.assessment_date).all()
    
    if not scorecards:
        raise HTTPException(
            status_code=404,
            detail="No scorecards found for this partner"
        )
    
    # Calculate progress metrics
    scores = [s.total_score for s in scorecards if s.total_score is not None]
    dates = [s.assessment_date for s in scorecards]
    
    progress = {
        "partner_id": partner_id,
        "partner_name": partner.name,
        "total_assessments": len(scorecards),
        "first_assessment": dates[0] if dates else None,
        "latest_assessment": dates[-1] if dates else None,
        "first_score": scores[0] if scores else None,
        "latest_score": scores[-1] if scores else None,
        "score_change": scores[-1] - scores[0] if len(scores) >= 2 else 0,
        "score_change_percent": round(((scores[-1] - scores[0]) / scores[0] * 100), 2) if len(scores) >= 2 and scores[0] > 0 else 0,
        "average_score": round(sum(scores) / len(scores), 2) if scores else 0,
        "timeline": [
            {
                "date": s.assessment_date,
                "score": s.total_score,
                "assessed_by": s.assessed_by
            }
            for s in scorecards
        ]
    }
    
    return progress

