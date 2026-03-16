import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.scenario import ScenarioModel
from app.dependencies import get_current_user

router = APIRouter()

@router.get("/{initiative_id}")
async def list_scenarios(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(ScenarioModel).where(ScenarioModel.initiative_id == initiative_id, ScenarioModel.is_current == True))
    return [json.loads(row.data) for row in r.scalars().all()]
