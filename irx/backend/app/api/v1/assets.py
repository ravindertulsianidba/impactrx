import json
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.user import User
from app.models.asset import AssetModel
from app.dependencies import get_current_user

router = APIRouter()

@router.get("/{initiative_id}")
async def list_assets(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(AssetModel).where(AssetModel.initiative_id == initiative_id, AssetModel.is_current == True))
    return [json.loads(row.data) for row in r.scalars().all()]
