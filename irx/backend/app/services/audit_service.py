import json
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.audit_event import AuditEvent

class AuditService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def log_event(self, initiative_id: str, event_type: str, event_data: dict = None,
                        user_id: str = None, agent_name: str = None, step: str = None):
        event = AuditEvent(
            initiative_id=initiative_id, event_type=event_type,
            event_data=json.dumps(event_data or {}),
            user_id=user_id, agent_name=agent_name, step=step,
        )
        self.db.add(event)
        await self.db.flush()

    async def get_trail(self, initiative_id: str) -> list[dict]:
        result = await self.db.execute(
            select(AuditEvent).where(AuditEvent.initiative_id == initiative_id)
            .order_by(AuditEvent.created_at.asc())
        )
        rows = result.scalars().all()
        return [{"id": r.id, "event_type": r.event_type, "agent_name": r.agent_name,
                 "step": r.step, "user_id": r.user_id,
                 "event_data": json.loads(r.event_data or "{}"),
                 "created_at": r.created_at.isoformat()} for r in rows]
