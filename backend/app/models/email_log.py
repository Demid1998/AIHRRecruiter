from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from ..database import Base


class EmailLog(Base):
    __tablename__ = "emails_log"
    
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    email_to = Column(Text)
    subject = Column(Text)
    body = Column(Text)
    status = Column(Text)
    sent_at = Column(DateTime(timezone=True), server_default=func.now())
