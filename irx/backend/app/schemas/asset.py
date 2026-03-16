from pydantic import BaseModel
from enum import Enum

class AssetType(str, Enum):
    scenario_case="scenario_case"; decision_guide="decision_guide"
    job_aid="job_aid"; assessment="assessment"; facilitator_guide="facilitator_guide"
    reference_card="reference_card"; reflection_prompt="reflection_prompt"
    coaching_guide="coaching_guide"

class DesignSpec(BaseModel):
    visual_pattern: str; text_density: str
    hierarchy_level: int; approved_pattern: bool
    color_guidance: str; layout_notes: str

class GeneratedAsset(BaseModel):
    asset_id: str; initiative_id: str; blueprint_id: str
    title: str; asset_type: AssetType; content: str
    capabilities_addressed: list[str]
    design_spec: DesignSpec; design_applied: bool = False
    word_count: int = 0; reading_level: str = ""
    qa_status: str = "pending"
