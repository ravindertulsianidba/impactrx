import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from app.database import Base

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    initiative_id = Column(String, ForeignKey("initiatives.id"), nullable=False)
    user_id = Column(String, nullable=True)
    event_type = Column(String(100), nullable=False)
    event_data = Column(Text, nullable=True)
    agent_name = Column(String(100), nullable=True)
    step = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
