import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.models.organisation import Organisation
from app.models.user import User, UserRole
from app.core.security import hash_password
from app.dependencies import get_current_user, require_org_admin

router = APIRouter()

@router.get("/me")
async def get_my_org(u: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(Organisation).where(Organisation.id == u.organisation_id))
    org = r.scalar_one_or_none()
    return {"id": org.id, "name": org.name, "slug": org.slug} if org else {}

class InviteRequest(BaseModel):
    email: EmailStr; full_name: str; role: str; password: str

@router.post("/me/users", status_code=201)
async def invite_user(req: InviteRequest, u: User = Depends(require_org_admin), db: AsyncSession = Depends(get_db)):
    new_user = User(email=req.email, full_name=req.full_name,
                    hashed_password=hash_password(req.password),
                    role=UserRole(req.role), organisation_id=u.organisation_id)
    db.add(new_user); await db.flush()
    return {"id": new_user.id, "email": new_user.email, "role": new_user.role.value}

@router.get("/me/users")
async def list_users(u: User = Depends(require_org_admin), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(User).where(User.organisation_id == u.organisation_id))
    return [{"id": x.id, "email": x.email, "full_name": x.full_name, "role": x.role.value, "is_active": x.is_active} for x in r.scalars().all()]
