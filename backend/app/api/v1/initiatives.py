from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.models.initiative import Initiative, WorkflowStep, InitiativeStatus
from app.models.user import User
from app.dependencies import get_current_user, require_workflow_role
from app.core.exceptions import NotFound
from app.orchestration.workflow_engine import STEP_LABELS, Step

router = APIRouter()

class InitiativeCreate(BaseModel):
    title: str; problem_statement: str; workspace_id: str | None = None

@router.get("/")
async def list_initiatives(u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Initiative).where(Initiative.organisation_id == u.organisation_id).order_by(Initiative.created_at.desc()))
    return [{"id": i.id, "title": i.title, "status": i.status.value,
             "current_step": i.current_step.value, "current_step_number": i.current_step_number,
             "is_stopped": i.is_stopped, "created_at": i.created_at.isoformat()} for i in r.scalars().all()]

@router.post("/", status_code=201)
async def create_initiative(req: InitiativeCreate, u: User = Depends(require_workflow_role), db: AsyncSession = Depends(get_db)):
    i = Initiative(title=req.title, organisation_id=u.organisation_id,
                   workspace_id=req.workspace_id, owner_id=u.id)
    db.add(i); await db.flush()
    return {"id": i.id, "title": i.title, "status": i.status.value, "current_step": i.current_step.value, "current_step_number": i.current_step_number}

@router.get("/{initiative_id}")
async def get_initiative(initiative_id: str, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Initiative).where(Initiative.id == initiative_id, Initiative.organisation_id == u.organisation_id))
    i = r.scalar_one_or_none()
    if not i: raise NotFound("Initiative")
    return {"id": i.id, "title": i.title, "status": i.status.value,
            "current_step": i.current_step.value, "current_step_number": i.current_step_number,
            "is_stopped": i.is_stopped, "stop_reason": i.stop_reason,
            "current_step_label": STEP_LABELS.get(Step(i.current_step.value), i.current_step.value),
            "created_at": i.created_at.isoformat()}
