import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, ForeignKey
from app.database import Base

class PerformanceBlueprintModel(Base):
    __tablename__ = "performance_blueprints"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    initiative_id = Column(String, ForeignKey("initiatives.id"), nullable=False)
    blueprint_id = Column(String, nullable=False, unique=True)
    version = Column(Integer, default=1)
    version_label = Column(String(20), default="1.0")
    decision_status = Column(String(50), default="draft")
    data = Column(Text, nullable=False)
    is_current = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
