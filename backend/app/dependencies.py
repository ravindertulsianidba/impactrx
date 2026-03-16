from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.core.security import decode_token
from app.core.exceptions import Unauthorized, Forbidden
from app.core.permissions import can_run_workflow, can_approve, can_admin_org
from app.models.user import User

bearer = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer),
    db: AsyncSession = Depends(get_db),
) -> User:
    payload = decode_token(credentials.credentials)
    if not payload or payload.get("type") != "access":
        raise Unauthorized()
    result = await db.execute(select(User).where(User.id == payload["sub"], User.is_active == True))
    user = result.scalar_one_or_none()
    if not user: raise Unauthorized()
    return user

async def require_workflow_role(u: User = Depends(get_current_user)) -> User:
    if not can_run_workflow(u.role): raise Forbidden("Workflow role required.")
    return u

async def require_reviewer_role(u: User = Depends(get_current_user)) -> User:
    if not can_approve(u.role): raise Forbidden("Reviewer role required.")
    return u

async def require_org_admin(u: User = Depends(get_current_user)) -> User:
    if not can_admin_org(u.role): raise Forbidden("Org admin role required.")
    return u
