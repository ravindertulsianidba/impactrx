from enum import Enum

class TaskType(str, Enum):
    diagnosis="diagnosis"; blueprint="blueprint"; capability_mapping="capability_mapping"
    system_design="system_design"; quality_assurance="quality_assurance"; governance="governance"
    scenario_generation="scenario_generation"; asset_generation="asset_generation"
    practice_loop="practice_loop"; intake="intake"; audience_context="audience_context"
    measurement="measurement"; visual_design="visual_design"

OPENAI_ROUTING = {
    TaskType.diagnosis:"gpt-4o", TaskType.blueprint:"gpt-4o",
    TaskType.capability_mapping:"gpt-4o", TaskType.system_design:"gpt-4o",
    TaskType.quality_assurance:"gpt-4o", TaskType.governance:"gpt-4o",
    TaskType.scenario_generation:"gpt-4o", TaskType.measurement:"gpt-4o",
    TaskType.asset_generation:"gpt-4o-mini", TaskType.practice_loop:"gpt-4o-mini",
    TaskType.intake:"gpt-4o-mini", TaskType.audience_context:"gpt-4o-mini",
    TaskType.visual_design:"gpt-4o-mini",
}
ANTHROPIC_ROUTING = {
    TaskType.diagnosis:"claude-3-5-sonnet-20241022", TaskType.blueprint:"claude-3-5-sonnet-20241022",
    TaskType.capability_mapping:"claude-3-5-sonnet-20241022", TaskType.system_design:"claude-3-5-sonnet-20241022",
    TaskType.quality_assurance:"claude-3-5-sonnet-20241022", TaskType.governance:"claude-3-5-sonnet-20241022",
    TaskType.scenario_generation:"claude-3-5-sonnet-20241022", TaskType.measurement:"claude-3-5-sonnet-20241022",
    TaskType.asset_generation:"claude-3-haiku-20240307", TaskType.practice_loop:"claude-3-haiku-20240307",
    TaskType.intake:"claude-3-haiku-20240307", TaskType.audience_context:"claude-3-haiku-20240307",
    TaskType.visual_design:"claude-3-haiku-20240307",
}

def get_model_for_task(provider: str, task: TaskType, default: str) -> str:
    if provider == "openai": return OPENAI_ROUTING.get(task, default)
    if provider == "anthropic": return ANTHROPIC_ROUTING.get(task, default)
    return default
