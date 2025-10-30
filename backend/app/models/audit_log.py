from sqlalchemy import Column, Integer, String, DateTime, Text, JSON
from sqlalchemy.sql import func
from ..database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    actor = Column(Text)
    action = Column(Text)
    object_type = Column(Text)
    object_id = Column(Integer)
    payload = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
