from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from app.database import get_db
from app.models.user import User
from app.dependencies import require_workflow_role
from app.services.workflow_service import WorkflowService

router = APIRouter()

class AdvanceRequest(BaseModel):
    initiative_id: str; problem_statement: str = ""

@router.post("/advance")
async def advance_workflow(req: AdvanceRequest, u: User = Depends(require_workflow_role), db: AsyncSession = Depends(get_db)):
    svc = WorkflowService(db)
    return await svc.advance(req.initiative_id, u.organisation_id, u.id, req.problem_statement)

@router.get("/status/{initiative_id}")
async def workflow_status(initiative_id: str, u: User = Depends(require_workflow_role), db: AsyncSession = Depends(get_db)):
    svc = WorkflowService(db)
    i = await svc.get_initiative(initiative_id, u.organisation_id)
    return {"initiative_id": initiative_id, "current_step": i.current_step.value,
            "current_step_number": i.current_step_number, "is_stopped": i.is_stopped,
            "stop_reason": i.stop_reason, "status": i.status.value}
