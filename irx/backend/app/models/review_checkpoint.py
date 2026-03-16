import uuid
from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum as SAEnum
from app.database import Base

class CheckpointType(str, Enum):
    diagnosis_review="diagnosis_review"; blueprint_review="blueprint_review"
    capability_system_review="capability_system_review"
    generated_outputs_review="generated_outputs_review"
    measurement_governance_review="measurement_governance_review"

class ReviewAction(str, Enum):
    pending="pending"; approved="approved"; rejected="rejected"
    revision_requested="revision_requested"; paused="paused"

class ReviewCheckpoint(Base):
    __tablename__ = "review_checkpoints"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    initiative_id = Column(String, ForeignKey("initiatives.id"), nullable=False)
    checkpoint_type = Column(SAEnum(CheckpointType), nullable=False)
    action = Column(SAEnum(ReviewAction), default=ReviewAction.pending)
    reviewer_id = Column(String, ForeignKey("users.id"), nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    snapshot_data = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
