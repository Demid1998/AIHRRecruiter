from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from ..database import get_db
from ..models.candidate import Candidate
from ..models.email_log import EmailLog
from ..models.user import User
from ..services.auth import get_current_user, require_role
from ..services.email_service import send_invite_email, send_rejection_email
from ..services.calendar_service import create_calendar_event

router = APIRouter(prefix="/api/candidates", tags=["candidates"])


class CandidateResponse(BaseModel):
    id: int
    name: Optional[str]
    telegram_id: Optional[str]
    email: Optional[str]
    role_applied: Optional[str]
    status: str
    meeting_datetime: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True


class CandidateDetailResponse(CandidateResponse):
    resume_url: Optional[str]
    interview_json: Optional[dict]
    parsed_resume: Optional[dict]
    ai_report: Optional[dict]


@router.get("", response_model=List[CandidateResponse])
async def get_candidates(
    status: Optional[str] = Query(None),
    role: Optional[str] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get list of candidates with optional filters (requires authentication)
    """
    query = db.query(Candidate)
    
    if status:
        query = query.filter(Candidate.status == status)
    
    if role:
        query = query.filter(Candidate.role_applied.ilike(f"%{role}%"))
    
    candidates = query.order_by(Candidate.created_at.desc()).offset(skip).limit(limit).all()
    
    return candidates


@router.get("/{candidate_id}", response_model=CandidateDetailResponse)
async def get_candidate(
    candidate_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed candidate information including AI report and transcript (requires authentication)
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    return candidate


class InviteRequest(BaseModel):
    meeting_datetime: datetime
    duration_min: int = 60
    calendar_user_id: int


class InviteResponse(BaseModel):
    status: str
    calendar_event_id: Optional[str]
    email_log_id: Optional[int]


@router.post("/{candidate_id}/invite", response_model=InviteResponse)
async def invite_candidate(
    candidate_id: int,
    request: InviteRequest,
    current_user: User = Depends(require_role(["hr", "admin"])),
    db: Session = Depends(get_db)
):
    """
    Invite candidate for interview - creates calendar event and sends email (requires HR/admin role)
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    if not candidate.email:
        raise HTTPException(status_code=400, detail="Candidate email not available")
    
    # Create calendar event
    calendar_result = await create_calendar_event(
        user_id=request.calendar_user_id,
        candidate_name=candidate.name or "Candidate",
        candidate_email=candidate.email,
        role=candidate.role_applied or "Position",
        meeting_datetime=request.meeting_datetime,
        duration_minutes=request.duration_min,
        db=db
    )
    
    meeting_link = calendar_result.get("meeting_link", "") if calendar_result else ""
    
    # Send email
    email_sent = await send_invite_email(
        candidate_name=candidate.name or "Candidate",
        candidate_email=candidate.email,
        role=candidate.role_applied or "Position",
        meeting_date=request.meeting_datetime.strftime("%d.%m.%Y"),
        meeting_time=request.meeting_datetime.strftime("%H:%M"),
        duration_min=request.duration_min,
        meeting_link=meeting_link,
        candidate_id=candidate_id,
        db=db
    )
    
    # Update candidate status and meeting datetime
    candidate.status = "invited"
    candidate.meeting_datetime = request.meeting_datetime
    db.commit()
    
    # Get email log ID
    email_log = db.query(EmailLog).filter(
        EmailLog.candidate_id == candidate_id
    ).order_by(EmailLog.sent_at.desc()).first()
    
    return InviteResponse(
        status="ok" if email_sent else "email_failed",
        calendar_event_id=calendar_result.get("event_id") if calendar_result else None,
        email_log_id=email_log.id if email_log else None
    )


class RejectRequest(BaseModel):
    reason: Optional[str] = None


@router.post("/{candidate_id}/reject")
async def reject_candidate(
    candidate_id: int,
    request: RejectRequest,
    current_user: User = Depends(require_role(["hr", "admin"])),
    db: Session = Depends(get_db)
):
    """
    Reject candidate and send rejection email (requires HR/admin role)
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # Send rejection email if email is available
    if candidate.email:
        await send_rejection_email(
            candidate_name=candidate.name or "Candidate",
            candidate_email=candidate.email,
            role=candidate.role_applied or "Position",
            candidate_id=candidate_id,
            db=db
        )
    
    # Update candidate status
    candidate.status = "rejected"
    db.commit()
    
    return {"status": "ok", "message": "Candidate rejected"}


class AskAIRequest(BaseModel):
    question: str
    asker_id: int


@router.post("/{candidate_id}/ask_ai")
async def ask_ai_about_candidate(
    candidate_id: int,
    request: AskAIRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Ask AI assistant a question about the candidate (requires authentication)
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    # For now, return a placeholder response
    # In production, this would call an HRAssistantAgent
    answer = f"Based on the candidate's profile, AI analysis suggests: [This feature requires OpenAI API integration]"
    
    return {
        "answer": answer,
        "id": candidate_id
    }


class UpdateStatusRequest(BaseModel):
    status: str


@router.patch("/{candidate_id}/status")
async def update_candidate_status(
    candidate_id: int,
    request: UpdateStatusRequest,
    current_user: User = Depends(require_role(["hr", "admin"])),
    db: Session = Depends(get_db)
):
    """
    Update candidate status manually (requires HR/admin role)
    """
    valid_statuses = ['new', 'screening', 'invited', 'rejected', 'hired', 'on_hold']
    
    if request.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of: {valid_statuses}")
    
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found")
    
    candidate.status = request.status
    db.commit()
    
    return {"status": "ok", "new_status": request.status}
