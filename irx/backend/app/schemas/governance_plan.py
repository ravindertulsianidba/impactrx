from pydantic import BaseModel

class ResponsibilityMap(BaseModel):
    ai_permitted_tasks: list[str]; human_required_tasks: list[str]
    mandatory_reviews: list[str]; prohibited_delegations: list[str]
    signoff_requirements: list[str]

class GovernancePlan(BaseModel):
    initiative_id: str; blueprint_id: str
    risk_level: str; approved_use_cases: list[str]
    restricted_use_cases: list[str]; verification_requirements: list[str]
    review_requirements: list[str]; escalation_triggers: list[str]
    responsibility_map: ResponsibilityMap | None = None
    data_handling_requirements: list[str] = []
    compliance_notes: list[str] = []
