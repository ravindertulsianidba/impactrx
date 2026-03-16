from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User
from app.dependencies import require_reviewer_role
from app.services.review_service import ReviewService

router = APIRouter()

class ReviewSubmit(BaseModel):
    checkpoint_id: str; action: str; review_notes: str = ""

@router.get("/{initiative_id}")
async def list_reviews(initiative_id: str, u: User = Depends(require_reviewer_role), db: AsyncSession = Depends(get_db)):
    return await ReviewService(db).get_pending(initiative_id)

@router.post("/submit")
async def submit_review(req: ReviewSubmit, u: User = Depends(require_reviewer_role), db: AsyncSession = Depends(get_db)):
    return await ReviewService(db).submit_review(req.checkpoint_id, req.action, u.id, req.review_notes)
