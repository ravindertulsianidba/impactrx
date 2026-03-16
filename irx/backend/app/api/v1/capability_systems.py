import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.capability_system import CapabilitySystemModel
from app.dependencies import get_current_user
from app.core.exceptions import NotFound

router = APIRouter()

@router.get("/{initiative_id}/current")
async def get_current(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(CapabilitySystemModel).where(CapabilitySystemModel.initiative_id == initiative_id, CapabilitySystemModel.is_current == True))
    row = r.scalar_one_or_none()
    if not row: raise NotFound("CapabilitySystemModel")
    return json.loads(row.data)
