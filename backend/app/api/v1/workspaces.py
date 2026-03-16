from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.models.workspace import Workspace
from app.models.user import User
from app.dependencies import get_current_user

router = APIRouter()

class WorkspaceCreate(BaseModel):
    name: str; description: str = ""

@router.get("/")
async def list_workspaces(u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Workspace).where(Workspace.organisation_id == u.organisation_id))
    return [{"id": w.id, "name": w.name, "description": w.description} for w in r.scalars().all()]

@router.post("/", status_code=201)
async def create_workspace(req: WorkspaceCreate, u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    w = Workspace(name=req.name, description=req.description, organisation_id=u.organisation_id)
    db.add(w); await db.flush()
    return {"id": w.id, "name": w.name}
