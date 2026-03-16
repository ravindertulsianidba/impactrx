from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.models.user import User
from app.dependencies import get_current_user
from app.services.decision_service import DecisionService

router = APIRouter()

@router.get("/{initiative_id}")
async def get_decision_chain(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    return await DecisionService(db).get_decision_chain(initiative_id)
