import uuid
from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import Column, String, Text, Boolean, DateTime, Integer, ForeignKey, Enum as SAEnum
from app.database import Base

class WorkflowStep(str, Enum):
    step_01_intake = "step_01_intake"
    step_02_diagnosis = "step_02_diagnosis"
    step_03_capability_mapping = "step_03_capability_mapping"
    step_04_blueprint = "step_04_blueprint"
    step_05_system_design = "step_05_system_design"
    step_06_scenario_design = "step_06_scenario_design"
    step_07_asset_generation = "step_07_asset_generation"
    step_08_visual_design = "step_08_visual_design"
    step_09_measurement = "step_09_measurement"
    step_10_governance = "step_10_governance"
    step_11_quality_assurance = "step_11_quality_assurance"
    step_12_human_review = "step_12_human_review"

class InitiativeStatus(str, Enum):
    intake="intake"; diagnosis="diagnosis"; capability_mapping="capability_mapping"
    blueprint_creation="blueprint_creation"; system_design="system_design"
    scenario_generation="scenario_generation"; asset_generation="asset_generation"
    design_orchestration="design_orchestration"; measurement_design="measurement_design"
    governance_validation="governance_validation"; quality_assurance="quality_assurance"
    human_review="human_review"; approved="approved"; paused="paused"; stopped="stopped"

class Initiative(Base):
    __tablename__ = "initiatives"
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False)
    status = Column(SAEnum(InitiativeStatus), default=InitiativeStatus.intake, nullable=False)
    current_step = Column(SAEnum(WorkflowStep), default=WorkflowStep.step_01_intake, nullable=False)
    current_step_number = Column(Integer, default=1, nullable=False)
    is_stopped = Column(Boolean, default=False)
    stop_reason = Column(Text, nullable=True)
    organisation_id = Column(String, ForeignKey("organisations.id"), nullable=False)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=True)
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
