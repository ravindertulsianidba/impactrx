import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from app.database import get_db
from app.models.user import User, UserRole
from app.models.organisation import Organisation
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from app.core.exceptions import Unauthorized
from app.dependencies import get_current_user

router = APIRouter()

class RegisterRequest(BaseModel):
    email: EmailStr; password: str; full_name: str; organisation_name: str

class TokenResponse(BaseModel):
    access_token: str; refresh_token: str; token_type: str = "bearer"; user_id: str; role: str

class RefreshRequest(BaseModel):
    refresh_token: str

@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, db: AsyncSession = Depends(get_db)):
    if (await db.execute(select(User).where(User.email == req.email))).scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered.")
    org = Organisation(name=req.organisation_name, slug=req.organisation_name.lower().replace(" ","-")+"-"+str(uuid.uuid4())[:6])
    db.add(org); await db.flush()
    user = User(email=req.email, hashed_password=hash_password(req.password), full_name=req.full_name,
                role=UserRole.org_admin, organisation_id=org.id)
    db.add(user); await db.flush()
    return TokenResponse(access_token=create_access_token(user.id, {"org_id": org.id, "role": user.role.value}),
        refresh_token=create_refresh_token(user.id), user_id=user.id, role=user.role.value)

@router.post("/login", response_model=TokenResponse)
async def login(form: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    r = await db.execute(select(User).where(User.email == form.username, User.is_active == True))
    user = r.scalar_one_or_none()
    if not user or not verify_password(form.password, user.hashed_password): raise Unauthorized()
    return TokenResponse(access_token=create_access_token(user.id, {"org_id": user.organisation_id, "role": user.role.value}),
        refresh_token=create_refresh_token(user.id), user_id=user.id, role=user.role.value)

@router.post("/refresh", response_model=TokenResponse)
async def refresh(req: RefreshRequest, db: AsyncSession = Depends(get_db)):
    payload = decode_token(req.refresh_token)
    if not payload or payload.get("type") != "refresh": raise Unauthorized()
    r = await db.execute(select(User).where(User.id == payload["sub"], User.is_active == True))
    user = r.scalar_one_or_none()
    if not user: raise Unauthorized()
    return TokenResponse(access_token=create_access_token(user.id, {"org_id": user.organisation_id, "role": user.role.value}),
        refresh_token=create_refresh_token(user.id), user_id=user.id, role=user.role.value)

@router.get("/me")
async def me(u: User = Depends(get_current_user)):
    return {"id": u.id, "email": u.email, "full_name": u.full_name, "role": u.role.value, "organisation_id": u.organisation_id}
