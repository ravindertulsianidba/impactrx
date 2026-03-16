from pydantic import BaseModel

class BehaviourIndicator(BaseModel):
    behaviour: str; observable: bool; mastery_evidence: str

class CapabilityCluster(BaseModel):
    cluster_name: str; rationale: str
    capabilities: list[str]; behaviours: list[BehaviourIndicator]
    role_groups: list[str]; priority: str = "high"
    current_level: str = ""; target_level: str = ""

class CapabilityMap(BaseModel):
    initiative_id: str; blueprint_id: str
    clusters: list[CapabilityCluster]
    critical_path: list[str]
    sequencing_rationale: str
    transfer_conditions: list[str]
