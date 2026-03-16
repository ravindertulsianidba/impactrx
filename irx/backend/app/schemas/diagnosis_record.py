from pydantic import BaseModel

class DiagnosisRecord(BaseModel):
    initiative_id: str
    is_learning_problem: bool
    confidence: str
    root_cause: str
    performance_gap: str
    business_metric: str
    contributing_factors: list[str]
    non_learning_factors: list[str]
    stop_condition: bool = False
    stop_reason: str = ""
    recommended_intervention_type: str
    diagnosis_rationale: str
    urgency: str = "medium"
