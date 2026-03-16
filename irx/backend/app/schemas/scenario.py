from pydantic import BaseModel

class DecisionPoint(BaseModel):
    point_id: str; situation: str; decision_required: str
    options: list[str]; correct_approach: str
    consequence_of_error: str; feedback_rationale: str

class Scenario(BaseModel):
    scenario_id: str; initiative_id: str; blueprint_id: str
    title: str; context: str; role_perspective: str
    difficulty: str; capability_cluster: str
    decision_points: list[DecisionPoint]
    evaluation_criteria: list[str]
    risk_signals: list[str]; governance_note: str = ""
    success_indicators: list[str]
