import json
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.decision_record import DecisionRecordModel

class DecisionService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def record_step_decision(self, initiative_id: str, blueprint_id: str | None,
            step: str, agent_name: str, decision_summary: str, rationale: str,
            inputs_considered: list[str], output_object_type: str,
            output_object_id: str | None = None, decision_maker: str = "AI_AGENT",
            confidence: str = "high", alternatives_considered: list[str] | None = None,
            constraints_applied: list[str] | None = None):
        record = DecisionRecordModel(
            initiative_id=initiative_id, blueprint_id=blueprint_id,
            data=json.dumps({
                "step": step, "agent_name": agent_name,
                "decision_summary": decision_summary, "rationale": rationale,
                "inputs_considered": inputs_considered,
                "output_object_type": output_object_type,
                "output_object_id": output_object_id,
                "decision_maker": decision_maker, "confidence": confidence,
                "alternatives_considered": alternatives_considered or [],
                "constraints_applied": constraints_applied or [],
                "recorded_at": datetime.now(timezone.utc).isoformat(),
            }), is_current=True,
        )
        self.db.add(record)
        await self.db.flush()

    async def get_decision_chain(self, initiative_id: str) -> list[dict]:
        result = await self.db.execute(
            select(DecisionRecordModel).where(DecisionRecordModel.initiative_id == initiative_id)
            .order_by(DecisionRecordModel.created_at.asc())
        )
        return [json.loads(r.data) for r in result.scalars().all()]
