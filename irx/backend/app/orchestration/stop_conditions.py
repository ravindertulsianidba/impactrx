"""
Stop conditions are mandatory governance enforcement, not errors.
They cannot be bypassed. If a stop condition is triggered, the workflow halts
and the initiative must be revised before proceeding.
"""
from dataclasses import dataclass

@dataclass
class StopConditionResult:
    triggered: bool; reason: str = ""; recommended_action: str = ""

def diagnosis_stop(diagnosis_data: dict) -> StopConditionResult:
    if diagnosis_data.get("stop_condition") or not diagnosis_data.get("is_learning_problem", True):
        reason = diagnosis_data.get("stop_reason") or "The DiagnosisAgent determined this is not a learning or capability problem."
        return StopConditionResult(
            triggered=True, reason=reason,
            recommended_action="Review the diagnosis findings. Address the non-learning factors identified before reconsidering this initiative."
        )
    return StopConditionResult(triggered=False)

def blueprint_stop(blueprint_data: dict) -> StopConditionResult:
    status = blueprint_data.get("decision_status", "")
    if status in ("rejected", "blocked"):
        return StopConditionResult(
            triggered=True,
            reason="The BlueprintAgent rejected the intervention. Capability requirements are vague, unmeasurable, or the selected intervention cannot plausibly close the stated gap.",
            recommended_action="Revisit the capability mapping and problem definition. A stronger problem statement and clearer success criteria are required."
        )
    return StopConditionResult(triggered=False)

def qa_stop(qa_data: dict) -> StopConditionResult:
    failures = [
        dim for dim in ["decision_alignment","instructional_alignment","design_quality","measurement_alignment","governance_alignment"]
        if qa_data.get(dim) == "fail"
    ]
    if failures:
        return StopConditionResult(
            triggered=True,
            reason=f"Quality Assurance failed on: {', '.join(failures)}.",
            recommended_action="Resolve all failed QA dimensions before this initiative can proceed to human review."
        )
    return StopConditionResult(triggered=False)
