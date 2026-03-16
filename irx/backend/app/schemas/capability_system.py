from pydantic import BaseModel
from enum import Enum

class ComponentType(str, Enum):
    foundation="foundation"; practice="practice"; reference="reference"
    reflection="reflection"; assessment="assessment"; coaching="coaching"

class DeliveryContext(str, Enum):
    pre_work="pre_work"; in_session="in_session"; post_session="post_session"
    on_the_job="on_the_job"; just_in_time="just_in_time"

class SystemComponent(BaseModel):
    component_id: str; title: str; component_type: ComponentType
    delivery_context: DeliveryContext; sequence_number: int
    capabilities_addressed: list[str]; estimated_duration: str
    design_rationale: str; success_criteria: str
    dependencies: list[str] = []

class SupportPlan(BaseModel):
    reinforcement_activities: list[str]
    manager_actions: list[str]; workflow_integration: list[str]
    spaced_practice_schedule: str

class CapabilitySystem(BaseModel):
    initiative_id: str; blueprint_id: str
    system_title: str; system_rationale: str
    components: list[SystemComponent]
    support_plan: SupportPlan
    total_duration: str; design_principles: list[str]
    what_was_not_built: list[str]
    why_not_a_course: str = ""
