from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.dependencies import get_current_user
from app.services.blueprint_service import BlueprintService

router = APIRouter()

@router.get("/{initiative_id}/current")
async def get_current_blueprint(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await BlueprintService(db).get_current(initiative_id)

@router.get("/{initiative_id}/history")
async def get_blueprint_history(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await BlueprintService(db).get_history(initiative_id)
