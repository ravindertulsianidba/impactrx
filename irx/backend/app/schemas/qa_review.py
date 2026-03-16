from pydantic import BaseModel

class QAReview(BaseModel):
    initiative_id: str
    decision_alignment: str
    instructional_alignment: str
    design_quality: str
    measurement_alignment: str
    governance_alignment: str
    overall_verdict: str
    issues: list[str]
    recommended_actions: list[str]
    critical_failures: list[str] = []
