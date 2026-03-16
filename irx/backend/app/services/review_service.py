import json
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.review_checkpoint import ReviewCheckpoint, ReviewAction, CheckpointType
from app.models.initiative import Initiative, InitiativeStatus, WorkflowStep
from app.services.audit_service import AuditService
from app.services.blueprint_service import BlueprintService
from app.core.exceptions import NotFound, Forbidden

class ReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.audit = AuditService(db)
        self.blueprint_svc = BlueprintService(db)

    async def get_pending(self, initiative_id: str) -> list[dict]:
        result = await self.db.execute(
            select(ReviewCheckpoint).where(ReviewCheckpoint.initiative_id == initiative_id)
            .order_by(ReviewCheckpoint.created_at.desc())
        )
        rows = result.scalars().all()
        return [{"id": r.id, "checkpoint_type": r.checkpoint_type.value,
                 "action": r.action.value, "review_notes": r.review_notes,
                 "reviewed_at": r.reviewed_at.isoformat() if r.reviewed_at else None,
                 "created_at": r.created_at.isoformat()} for r in rows]

    async def submit_review(self, checkpoint_id: str, action: str,
                            reviewer_id: str, notes: str = "") -> dict:
        result = await self.db.execute(
            select(ReviewCheckpoint).where(ReviewCheckpoint.id == checkpoint_id)
        )
        checkpoint = result.scalar_one_or_none()
        if not checkpoint: raise NotFound("Review checkpoint")

        review_action = ReviewAction(action)
        checkpoint.action = review_action
        checkpoint.reviewer_id = reviewer_id
        checkpoint.review_notes = notes
        checkpoint.reviewed_at = datetime.now(timezone.utc)

        initiative_id = checkpoint.initiative_id

        if review_action == ReviewAction.approved:
            if checkpoint.checkpoint_type == CheckpointType.blueprint_review:
                await self.blueprint_svc.update_status(initiative_id, "approved")
            new_status = self._approval_status(checkpoint.checkpoint_type)
            await self.db.execute(
                update(Initiative).where(Initiative.id == initiative_id)
                .values(status=new_status)
            )
        elif review_action == ReviewAction.rejected:
            await self.db.execute(
                update(Initiative).where(Initiative.id == initiative_id)
                .values(is_stopped=True, stop_reason=f"Rejected at {checkpoint.checkpoint_type.value}: {notes}")
            )
        elif review_action == ReviewAction.paused:
            await self.db.execute(
                update(Initiative).where(Initiative.id == initiative_id)
                .values(status=InitiativeStatus.paused)
            )

        await self.audit.log_event(initiative_id, f"REVIEW_{action.upper()}",
            {"checkpoint_type": checkpoint.checkpoint_type.value, "notes": notes}, user_id=reviewer_id)
        await self.db.flush()
        return {"checkpoint_id": checkpoint_id, "action": action, "initiative_id": initiative_id}

    def _approval_status(self, ctype: CheckpointType) -> InitiativeStatus:
        mapping = {
            CheckpointType.diagnosis_review: InitiativeStatus.capability_mapping,
            CheckpointType.blueprint_review: InitiativeStatus.system_design,
            CheckpointType.capability_system_review: InitiativeStatus.scenario_generation,
            CheckpointType.generated_outputs_review: InitiativeStatus.measurement_design,
            CheckpointType.measurement_governance_review: InitiativeStatus.quality_assurance,
        }
        return mapping.get(ctype, InitiativeStatus.human_review)
