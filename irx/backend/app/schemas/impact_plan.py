from pydantic import BaseModel

class ImpactPlan(BaseModel):
    initiative_id: str; blueprint_id: str
    activity_indicators: list[str]
    capability_indicators: list[str]
    performance_indicators: list[str]
    baseline_requirements: list[str]
    collection_frequency: str
    reporting_narrative: str
    leading_indicators: list[str] = []
    lagging_indicators: list[str] = []
    measurement_timeline: str = ""
