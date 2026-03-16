import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.performance_blueprint import PerformanceBlueprintModel
from app.core.exceptions import NotFound

class BlueprintService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_current(self, initiative_id: str) -> dict:
        result = await self.db.execute(
            select(PerformanceBlueprintModel).where(
                PerformanceBlueprintModel.initiative_id == initiative_id,
                PerformanceBlueprintModel.is_current == True,
            )
        )
        row = result.scalar_one_or_none()
        if not row: raise NotFound("Performance Blueprint")
        return json.loads(row.data)

    async def get_history(self, initiative_id: str) -> list[dict]:
        result = await self.db.execute(
            select(PerformanceBlueprintModel).where(
                PerformanceBlueprintModel.initiative_id == initiative_id,
            ).order_by(PerformanceBlueprintModel.version.desc())
        )
        return [{"version": r.version, "version_label": r.version_label,
                 "decision_status": r.decision_status, "created_at": r.created_at.isoformat(),
                 "is_current": r.is_current} for r in result.scalars().all()]

    async def update_status(self, initiative_id: str, status: str):
        await self.db.execute(
            update(PerformanceBlueprintModel).where(
                PerformanceBlueprintModel.initiative_id == initiative_id,
                PerformanceBlueprintModel.is_current == True,
            ).values(decision_status=status)
        )
