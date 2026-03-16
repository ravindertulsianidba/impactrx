import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.orchestration.orchestrator import Orchestrator, InitiativeContext
from app.orchestration.workflow_engine import WorkflowState, Step, STEP_LABELS
from app.models.initiative import Initiative, WorkflowStep, InitiativeStatus
from app.models.performance_blueprint import PerformanceBlueprintModel
from app.models.problem_record import ProblemRecordModel
from app.models.diagnosis_record import DiagnosisRecordModel
from app.models.audience_context import AudienceContextModel
from app.models.capability_map import CapabilityMapModel
from app.models.capability_system import CapabilitySystemModel
from app.models.scenario import ScenarioModel
from app.models.practice_loop import PracticeLoopModel
from app.models.asset import AssetModel
from app.models.governance_plan import GovernancePlanModel
from app.models.impact_plan import ImpactPlanModel
from app.models.review_checkpoint import ReviewCheckpoint, CheckpointType, ReviewAction
from app.services.audit_service import AuditService
from app.services.decision_service import DecisionService
from app.core.exceptions import NotFound, WorkflowViolation, StopConditionTriggered

STEP_AGENT = {
    Step.INTAKE:"IntakeAgent", Step.DIAGNOSIS:"DiagnosisAgent",
    Step.CAPABILITY_MAPPING:"CapabilityMappingAgent + AudienceContextAgent",
    Step.BLUEPRINT:"BlueprintAgent", Step.SYSTEM_DESIGN:"CapabilitySystemDesignerAgent",
    Step.SCENARIO_DESIGN:"ScenarioGenerationAgent + PracticeLoopAgent",
    Step.ASSET_GENERATION:"AssetGenerationAgent", Step.VISUAL_DESIGN:"DesignIntelligenceAgent",
    Step.MEASUREMENT:"ImpactMeasurementAgent", Step.GOVERNANCE:"GovernanceRiskAgent",
    Step.QUALITY_ASSURANCE:"QualityAssuranceAgent", Step.HUMAN_REVIEW:"ReviewOrchestration",
}
CHECKPOINT_MAP = {
    Step.DIAGNOSIS: CheckpointType.diagnosis_review,
    Step.BLUEPRINT: CheckpointType.blueprint_review,
    Step.SYSTEM_DESIGN: CheckpointType.capability_system_review,
    Step.VISUAL_DESIGN: CheckpointType.generated_outputs_review,
    Step.GOVERNANCE: CheckpointType.measurement_governance_review,
}
STEP_STATUS = {
    Step.INTAKE:InitiativeStatus.intake, Step.DIAGNOSIS:InitiativeStatus.diagnosis,
    Step.CAPABILITY_MAPPING:InitiativeStatus.capability_mapping,
    Step.BLUEPRINT:InitiativeStatus.blueprint_creation,
    Step.SYSTEM_DESIGN:InitiativeStatus.system_design,
    Step.SCENARIO_DESIGN:InitiativeStatus.scenario_generation,
    Step.ASSET_GENERATION:InitiativeStatus.asset_generation,
    Step.VISUAL_DESIGN:InitiativeStatus.design_orchestration,
    Step.MEASUREMENT:InitiativeStatus.measurement_design,
    Step.GOVERNANCE:InitiativeStatus.governance_validation,
    Step.QUALITY_ASSURANCE:InitiativeStatus.quality_assurance,
    Step.HUMAN_REVIEW:InitiativeStatus.human_review,
}

class WorkflowService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)
        self.decisions = DecisionService(db)

    async def get_initiative(self, initiative_id: str, org_id: str) -> Initiative:
        r = await self.db.execute(select(Initiative).where(
            Initiative.id == initiative_id, Initiative.organisation_id == org_id))
        i = r.scalar_one_or_none()
        if not i: raise NotFound("Initiative")
        return i

    async def advance(self, initiative_id: str, org_id: str, user_id: str,
                      problem_statement: str = "") -> dict:
        initiative = await self.get_initiative(initiative_id, org_id)
        if initiative.is_stopped:
            raise WorkflowViolation(f"Initiative is stopped: {initiative.stop_reason}")
        current_step = Step(initiative.current_step.value)
        ctx = await self._load_context(initiative_id, problem_statement or initiative.title)
        state = WorkflowState(initiative_id=initiative_id, current_step=current_step)
        orchestrator = Orchestrator()
        ctx, state = await orchestrator.run_step(ctx, state, current_step)
        if state.is_stopped:
            await self.db.execute(update(Initiative).where(Initiative.id == initiative_id)
                .values(is_stopped=True, stop_reason=state.stop_reason, status=InitiativeStatus.stopped))
            await self.audit.log_event(initiative_id, "STOP_CONDITION",
                {"reason": state.stop_reason}, user_id=user_id, step=current_step.value)
            raise StopConditionTriggered(state.stop_reason, "Review and revise before continuing.")
        bp_id = ctx.performance_blueprint.blueprint_id if ctx.performance_blueprint and hasattr(ctx.performance_blueprint, "blueprint_id") else None
        await self._persist(initiative_id, current_step, ctx, bp_id)
        await self.decisions.record_step_decision(
            initiative_id=initiative_id, blueprint_id=bp_id, step=current_step.value,
            agent_name=STEP_AGENT.get(current_step, "Agent"),
            decision_summary=f"Completed {STEP_LABELS.get(current_step, current_step.value)}",
            rationale="Step completed per platform orchestration rules.",
            inputs_considered=["previous step outputs"], output_object_type=current_step.value,
        )
        next_step = state.current_step
        new_status = STEP_STATUS.get(next_step, InitiativeStatus.intake)
        await self.db.execute(update(Initiative).where(Initiative.id == initiative_id)
            .values(current_step=WorkflowStep(next_step.value),
                    current_step_number=initiative.current_step_number + 1,
                    status=new_status))
        awaiting = False
        if current_step in CHECKPOINT_MAP:
            cp = ReviewCheckpoint(initiative_id=initiative_id,
                checkpoint_type=CHECKPOINT_MAP[current_step], action=ReviewAction.pending)
            self.db.add(cp)
            awaiting = True
        await self.audit.log_event(initiative_id, "STEP_COMPLETE",
            {"completed": current_step.value, "next": next_step.value},
            user_id=user_id, agent_name=STEP_AGENT.get(current_step), step=current_step.value)
        return {"completed_step": current_step.value, "next_step": next_step.value,
                "awaiting_review": awaiting, "initiative_id": initiative_id}

    async def _load_context(self, initiative_id: str, problem_statement: str) -> InitiativeContext:
        ctx = InitiativeContext(initiative_id=initiative_id, problem_statement=problem_statement)
        async def latest(m):
            r = await self.db.execute(select(m).where(
                m.initiative_id == initiative_id, m.is_current == True))
            return r.scalar_one_or_none()
        pr = await latest(ProblemRecordModel)
        if pr: ctx.problem_statement = json.loads(pr.data).get("problem_statement", problem_statement)
        dr = await latest(DiagnosisRecordModel)
        if dr:
            from app.schemas.diagnosis_record import DiagnosisRecord
            ctx.diagnosis_record = DiagnosisRecord(**json.loads(dr.data))
        ac = await latest(AudienceContextModel)
        if ac:
            from app.schemas.audience_context import AudienceContext
            ctx.audience_context = AudienceContext(**json.loads(ac.data))
        cm = await latest(CapabilityMapModel)
        if cm:
            from app.schemas.capability_map import CapabilityMap
            ctx.capability_map = CapabilityMap(**json.loads(cm.data))
        bp = await latest(PerformanceBlueprintModel)
        if bp:
            from app.schemas.performance_blueprint import PerformanceBlueprint
            ctx.performance_blueprint = PerformanceBlueprint(**json.loads(bp.data))
        cs = await latest(CapabilitySystemModel)
        if cs:
            from app.schemas.capability_system import CapabilitySystem
            ctx.capability_system = CapabilitySystem(**json.loads(cs.data))
        gp = await latest(GovernancePlanModel)
        if gp:
            from app.schemas.governance_plan import GovernancePlan
            ctx.governance_plan = GovernancePlan(**json.loads(gp.data))
        ip = await latest(ImpactPlanModel)
        if ip:
            from app.schemas.impact_plan import ImpactPlan
            ctx.impact_plan = ImpactPlan(**json.loads(ip.data))
        sc_r = await self.db.execute(select(ScenarioModel).where(
            ScenarioModel.initiative_id == initiative_id, ScenarioModel.is_current == True))
        ctx.scenarios = [json.loads(r.data) for r in sc_r.scalars().all()]
        as_r = await self.db.execute(select(AssetModel).where(
            AssetModel.initiative_id == initiative_id, AssetModel.is_current == True))
        ctx.assets = [json.loads(r.data) for r in as_r.scalars().all()]
        return ctx

    async def _persist(self, initiative_id: str, step: Step, ctx: InitiativeContext, bp_id: str | None):
        def save(model_class, obj, **kw):
            if obj is None: return
            raw = obj.model_dump_json() if hasattr(obj, "model_dump_json") else json.dumps(obj)
            self.db.add(model_class(initiative_id=initiative_id, blueprint_id=bp_id, data=raw, is_current=True, **kw))
        if step == Step.INTAKE and ctx.problem_record:
            save(ProblemRecordModel, None); self.db.add(ProblemRecordModel(
                initiative_id=initiative_id, blueprint_id=None,
                data=json.dumps(ctx.problem_record) if isinstance(ctx.problem_record, dict) else ctx.problem_record, is_current=True))
        elif step == Step.DIAGNOSIS:
            if ctx.diagnosis_record: save(DiagnosisRecordModel, ctx.diagnosis_record)
            if ctx.audience_context: save(AudienceContextModel, ctx.audience_context)
        elif step == Step.CAPABILITY_MAPPING:
            if ctx.audience_context: save(AudienceContextModel, ctx.audience_context)
            if ctx.capability_map: save(CapabilityMapModel, ctx.capability_map)
        elif step == Step.BLUEPRINT and ctx.performance_blueprint:
            bp = ctx.performance_blueprint
            self.db.add(PerformanceBlueprintModel(
                initiative_id=initiative_id,
                blueprint_id=bp.blueprint_id if hasattr(bp,"blueprint_id") else bp_id or "bp_unknown",
                version=1, version_label="1.0",
                decision_status=bp.decision_status.value if hasattr(bp.decision_status,"value") else str(bp.decision_status),
                data=bp.model_dump_json() if hasattr(bp,"model_dump_json") else json.dumps(bp),
                is_current=True))
        elif step == Step.SYSTEM_DESIGN and ctx.capability_system: save(CapabilitySystemModel, ctx.capability_system)
        elif step == Step.SCENARIO_DESIGN:
            for s in ctx.scenarios:
                self.db.add(ScenarioModel(initiative_id=initiative_id, blueprint_id=bp_id,
                    data=s.model_dump_json() if hasattr(s,"model_dump_json") else json.dumps(s), is_current=True))
            for pl in ctx.practice_loops:
                self.db.add(PracticeLoopModel(initiative_id=initiative_id, blueprint_id=bp_id,
                    data=pl.model_dump_json() if hasattr(pl,"model_dump_json") else json.dumps(pl), is_current=True))
        elif step in (Step.ASSET_GENERATION, Step.VISUAL_DESIGN):
            for a in ctx.assets:
                self.db.add(AssetModel(initiative_id=initiative_id, blueprint_id=bp_id,
                    data=a.model_dump_json() if hasattr(a,"model_dump_json") else json.dumps(a), is_current=True))
        elif step == Step.MEASUREMENT and ctx.impact_plan: save(ImpactPlanModel, ctx.impact_plan)
        elif step == Step.GOVERNANCE and ctx.governance_plan: save(GovernancePlanModel, ctx.governance_plan)
        await self.db.flush()
