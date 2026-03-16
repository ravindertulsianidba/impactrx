from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum

class InterventionType(str, Enum):
    structured_learning="structured_learning"; job_aid="job_aid"
    coaching="coaching"; process_change="process_change"
    community_of_practice="community_of_practice"; blended="blended"
    performance_support="performance_support"; no_learning_needed="no_learning_needed"

class DecisionStatus(str, Enum):
    draft="draft"; pending_review="pending_review"
    approved="approved"; rejected="rejected"; revision_requested="revision_requested"

class CapabilityRequirement(BaseModel):
    capability: str; behaviours: list[str]
    role_groups: list[str]; priority: str = "high"

class InterventionStrategy(BaseModel):
    primary_type: InterventionType; rationale: str
    alternatives_considered: list[str]; constraints: list[str]

class MeasurementSignals(BaseModel):
    activity_indicators: list[str]
    capability_indicators: list[str]
    performance_indicators: list[str]

class GovernanceFlags(BaseModel):
    risk_level: str = "medium"
    human_oversight_required: bool = True
    ai_content_disclosure_needed: bool = False
    escalation_conditions: list[str] = []

class PerformanceBlueprint(BaseModel):
    blueprint_id: str
    initiative_id: str
    business_problem: str
    performance_gap: str
    business_metric: str
    target_outcome: str
    audience_summary: str
    root_cause_analysis: str
    capability_requirements: list[CapabilityRequirement]
    non_learning_factors: list[str]
    intervention_strategy: InterventionStrategy
    measurement_signals: MeasurementSignals
    governance: GovernanceFlags
    decision_status: DecisionStatus = DecisionStatus.draft
    version: int = 1
    version_label: str = "1.0"
    blueprint_rationale: str = ""
    constraints: list[str] = []
    assumptions: list[str] = []
