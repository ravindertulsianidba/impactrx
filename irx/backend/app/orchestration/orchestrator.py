"""
Orchestrator: runs each step, checks stop conditions, and passes real structured
objects between agents. No stubbing. Every agent receives real context.
"""
import json
from dataclasses import dataclass, field
from app.orchestration.workflow_engine import Step, WorkflowState
from app.orchestration.stop_conditions import diagnosis_stop, blueprint_stop, qa_stop

@dataclass
class InitiativeContext:
    initiative_id: str
    problem_statement: str
    problem_record: dict | None = None
    diagnosis_record: object | None = None
    audience_context: object | None = None
    capability_map: object | None = None
    performance_blueprint: object | None = None
    capability_system: object | None = None
    scenarios: list = field(default_factory=list)
    practice_loops: list = field(default_factory=list)
    assets: list = field(default_factory=list)
    governance_plan: object | None = None
    impact_plan: object | None = None
    qa_review: object | None = None

class Orchestrator:
    async def run_step(self, ctx: InitiativeContext, state: WorkflowState, step: Step):
        handlers = {
            Step.INTAKE:            self._intake,
            Step.DIAGNOSIS:         self._diagnosis,
            Step.CAPABILITY_MAPPING: self._capability_mapping,
            Step.BLUEPRINT:         self._blueprint,
            Step.SYSTEM_DESIGN:     self._system_design,
            Step.SCENARIO_DESIGN:   self._scenario_design,
            Step.ASSET_GENERATION:  self._asset_generation,
            Step.VISUAL_DESIGN:     self._visual_design,
            Step.MEASUREMENT:       self._measurement,
            Step.GOVERNANCE:        self._governance,
            Step.QUALITY_ASSURANCE: self._quality_assurance,
            Step.HUMAN_REVIEW:      self._human_review,
        }
        handler = handlers.get(step)
        if not handler:
            raise ValueError(f"No handler for step: {step}")
        ctx, state = await handler(ctx, state)
        return ctx, state

    async def _intake(self, ctx, state):
        from app.agents.intake_agent import IntakeAgent
        result = await IntakeAgent().run({"initiative_id": ctx.initiative_id, "problem_statement": ctx.problem_statement})
        ctx.problem_record = result
        state.mark_complete(Step.INTAKE)
        return ctx, state

    async def _diagnosis(self, ctx, state):
        from app.agents.diagnosis_agent import DiagnosisAgent
        record = await DiagnosisAgent().run({"initiative_id": ctx.initiative_id, "problem_statement": ctx.problem_statement, "problem_record": ctx.problem_record})
        ctx.diagnosis_record = record
        stop = diagnosis_stop(record.model_dump() if hasattr(record,"model_dump") else record)
        if stop.triggered:
            state.is_stopped = True; state.stop_reason = stop.reason
            return ctx, state
        state.mark_complete(Step.DIAGNOSIS)
        return ctx, state

    async def _capability_mapping(self, ctx, state):
        from app.agents.audience_context_agent import AudienceContextAgent
        from app.agents.capability_mapping_agent import CapabilityMappingAgent
        diag = ctx.diagnosis_record.model_dump() if hasattr(ctx.diagnosis_record,"model_dump") else {}
        ctx.audience_context = await AudienceContextAgent().run({"initiative_id": ctx.initiative_id, "diagnosis": diag})
        ctx.capability_map = await CapabilityMappingAgent().run({"initiative_id": ctx.initiative_id, "diagnosis": diag, "audience_context": ctx.audience_context.model_dump() if hasattr(ctx.audience_context,"model_dump") else {}})
        state.mark_complete(Step.CAPABILITY_MAPPING)
        return ctx, state

    async def _blueprint(self, ctx, state):
        from app.agents.blueprint_agent import BlueprintAgent
        bp = await BlueprintAgent().run({
            "initiative_id": ctx.initiative_id,
            "diagnosis_record": ctx.diagnosis_record.model_dump() if hasattr(ctx.diagnosis_record,"model_dump") else {},
            "capability_map": ctx.capability_map.model_dump() if hasattr(ctx.capability_map,"model_dump") else {},
            "audience_context": ctx.audience_context.model_dump() if hasattr(ctx.audience_context,"model_dump") else {},
        })
        ctx.performance_blueprint = bp
        stop = blueprint_stop(bp.model_dump() if hasattr(bp,"model_dump") else bp)
        if stop.triggered:
            state.is_stopped = True; state.stop_reason = stop.reason
            return ctx, state
        state.mark_complete(Step.BLUEPRINT)
        return ctx, state

    async def _system_design(self, ctx, state):
        from app.agents.capability_system_designer_agent import CapabilitySystemDesignerAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        ctx.capability_system = await CapabilitySystemDesignerAgent().run({"initiative_id": ctx.initiative_id, "blueprint": bp})
        state.mark_complete(Step.SYSTEM_DESIGN)
        return ctx, state

    async def _scenario_design(self, ctx, state):
        from app.agents.scenario_generation_agent import ScenarioGenerationAgent
        from app.agents.practice_loop_agent import PracticeLoopAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        cs = ctx.capability_system.model_dump() if hasattr(ctx.capability_system,"model_dump") else {}
        sc_data = await ScenarioGenerationAgent().run({"initiative_id": ctx.initiative_id, "blueprint": bp, "capability_system": cs})
        if isinstance(sc_data, list): ctx.scenarios = sc_data
        elif isinstance(sc_data, dict) and "scenarios" in sc_data: ctx.scenarios = sc_data["scenarios"]
        pl_data = await PracticeLoopAgent().run({"initiative_id": ctx.initiative_id, "scenarios": sc_data})
        if isinstance(pl_data, list): ctx.practice_loops = pl_data
        elif isinstance(pl_data, dict) and "practice_loops" in pl_data: ctx.practice_loops = pl_data["practice_loops"]
        state.mark_complete(Step.SCENARIO_DESIGN)
        return ctx, state

    async def _asset_generation(self, ctx, state):
        from app.agents.asset_generation_agent import AssetGenerationAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        cs = ctx.capability_system.model_dump() if hasattr(ctx.capability_system,"model_dump") else {}
        result = await AssetGenerationAgent().run({"initiative_id": ctx.initiative_id, "blueprint": bp, "capability_system": cs, "scenarios": [s.model_dump() if hasattr(s,"model_dump") else s for s in ctx.scenarios]})
        if isinstance(result, list): ctx.assets = result
        elif isinstance(result, dict) and "assets" in result: ctx.assets = result["assets"]
        state.mark_complete(Step.ASSET_GENERATION)
        return ctx, state

    async def _visual_design(self, ctx, state):
        from app.agents.design_intelligence_agent import DesignIntelligenceAgent
        assets_raw = [a.model_dump() if hasattr(a,"model_dump") else a for a in ctx.assets]
        result = await DesignIntelligenceAgent().run({"initiative_id": ctx.initiative_id, "assets": assets_raw})
        if isinstance(result, list): ctx.assets = result
        elif isinstance(result, dict) and "assets" in result: ctx.assets = result["assets"]
        state.mark_complete(Step.VISUAL_DESIGN)
        return ctx, state

    async def _measurement(self, ctx, state):
        from app.agents.impact_measurement_agent import ImpactMeasurementAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        ctx.impact_plan = await ImpactMeasurementAgent().run({"initiative_id": ctx.initiative_id, "blueprint": bp})
        state.mark_complete(Step.MEASUREMENT)
        return ctx, state

    async def _governance(self, ctx, state):
        from app.agents.governance_risk_agent import GovernanceRiskAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        ctx.governance_plan = await GovernanceRiskAgent().run({"initiative_id": ctx.initiative_id, "blueprint": bp, "assets": [a.model_dump() if hasattr(a,"model_dump") else a for a in ctx.assets]})
        state.mark_complete(Step.GOVERNANCE)
        return ctx, state

    async def _quality_assurance(self, ctx, state):
        from app.agents.quality_assurance_agent import QualityAssuranceAgent
        bp = ctx.performance_blueprint.model_dump() if hasattr(ctx.performance_blueprint,"model_dump") else {}
        qa = await QualityAssuranceAgent().run({
            "initiative_id": ctx.initiative_id, "blueprint": bp,
            "capability_system": ctx.capability_system.model_dump() if hasattr(ctx.capability_system,"model_dump") else {},
            "assets": [a.model_dump() if hasattr(a,"model_dump") else a for a in ctx.assets],
            "impact_plan": ctx.impact_plan.model_dump() if hasattr(ctx.impact_plan,"model_dump") else {},
            "governance_plan": ctx.governance_plan.model_dump() if hasattr(ctx.governance_plan,"model_dump") else {},
        })
        ctx.qa_review = qa
        stop = qa_stop(qa.model_dump() if hasattr(qa,"model_dump") else qa)
        if stop.triggered:
            state.is_stopped = True; state.stop_reason = stop.reason
            return ctx, state
        state.mark_complete(Step.QUALITY_ASSURANCE)
        return ctx, state

    async def _human_review(self, ctx, state):
        state.mark_complete(Step.HUMAN_REVIEW)
        state.awaiting_review = True
        state.checkpoint_type = "final_human_review"
        return ctx, state
