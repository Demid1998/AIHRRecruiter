from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, CheckConstraint
from sqlalchemy.sql import func
from ..database import Base


class Candidate(Base):
    __tablename__ = "candidates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(Text)
    telegram_id = Column(Text, unique=True, index=True)
    email = Column(Text)
    role_applied = Column(Text)
    resume_url = Column(Text)
    interview_json = Column(JSON)
    parsed_resume = Column(JSON)
    ai_report = Column(JSON)
    status = Column(Text, default='new')
    meeting_datetime = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    __table_args__ = (
        CheckConstraint(
            "status IN ('new', 'screening', 'invited', 'rejected', 'hired', 'on_hold')",
            name="check_candidate_status"
        ),
    )
