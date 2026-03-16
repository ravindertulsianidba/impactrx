import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.governance_plan import GovernancePlanModel
from app.dependencies import get_current_user
from app.core.exceptions import NotFound

router = APIRouter()

@router.get("/{initiative_id}/current")
async def get_current(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(GovernancePlanModel).where(GovernancePlanModel.initiative_id == initiative_id, GovernancePlanModel.is_current == True))
    row = r.scalar_one_or_none()
    if not row: raise NotFound("GovernancePlanModel")
    return json.loads(row.data)
