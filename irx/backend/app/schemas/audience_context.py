from pydantic import BaseModel

class RoleGroup(BaseModel):
    role_name: str; size_estimate: str
    current_proficiency: str; learning_context: str
    motivation_level: str; barriers: list[str]

class AudienceContext(BaseModel):
    initiative_id: str
    primary_role_groups: list[RoleGroup]
    shared_context: str
    delivery_constraints: list[str]
    technology_access: str
    prior_training_history: str
    cultural_considerations: list[str]
    recommended_modalities: list[str]
