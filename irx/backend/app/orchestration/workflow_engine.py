from enum import Enum
from dataclasses import dataclass, field

class Step(str, Enum):
    INTAKE="step_01_intake"; DIAGNOSIS="step_02_diagnosis"
    CAPABILITY_MAPPING="step_03_capability_mapping"; BLUEPRINT="step_04_blueprint"
    SYSTEM_DESIGN="step_05_system_design"; SCENARIO_DESIGN="step_06_scenario_design"
    ASSET_GENERATION="step_07_asset_generation"; VISUAL_DESIGN="step_08_visual_design"
    MEASUREMENT="step_09_measurement"; GOVERNANCE="step_10_governance"
    QUALITY_ASSURANCE="step_11_quality_assurance"; HUMAN_REVIEW="step_12_human_review"

STEP_SEQUENCE = list(Step)
STEP_LABELS = {
    Step.INTAKE:"Problem Intake", Step.DIAGNOSIS:"Performance Diagnosis",
    Step.CAPABILITY_MAPPING:"Capability Mapping", Step.BLUEPRINT:"Performance Blueprint",
    Step.SYSTEM_DESIGN:"Capability System Design", Step.SCENARIO_DESIGN:"Scenario & Practice Design",
    Step.ASSET_GENERATION:"Asset Generation", Step.VISUAL_DESIGN:"Visual Design Orchestration",
    Step.MEASUREMENT:"Measurement Design", Step.GOVERNANCE:"Governance Validation",
    Step.QUALITY_ASSURANCE:"Quality Assurance", Step.HUMAN_REVIEW:"Final Human Review",
}
CHECKPOINT_STEPS = {
    Step.DIAGNOSIS, Step.BLUEPRINT, Step.SYSTEM_DESIGN,
    Step.QUALITY_ASSURANCE, Step.HUMAN_REVIEW,
}

@dataclass
class WorkflowState:
    initiative_id: str
    current_step: Step
    completed_steps: list[Step] = field(default_factory=list)
    is_stopped: bool = False
    stop_reason: str = ""
    awaiting_review: bool = False
    checkpoint_type: str = ""

    def next_step(self) -> Step | None:
        idx = STEP_SEQUENCE.index(self.current_step)
        return STEP_SEQUENCE[idx+1] if idx+1 < len(STEP_SEQUENCE) else None

    def can_proceed_to(self, step: Step) -> bool:
        if self.is_stopped: return False
        if step in CHECKPOINT_STEPS:
            return step not in self.completed_steps
        return True

    def mark_complete(self, step: Step):
        if step not in self.completed_steps:
            self.completed_steps.append(step)
        nxt = self.next_step()
        if nxt:
            self.current_step = nxt
        if step in CHECKPOINT_STEPS:
            self.awaiting_review = True
            self.checkpoint_type = step.value
