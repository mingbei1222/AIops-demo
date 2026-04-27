from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import get_current_user
from src.core.responses import ok
from src.db.models import User
from src.db.session import get_db
from src.models.user import UserCreate, UserLogin, UserPublic
from src.services.user import user_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register")
async def register(body: UserCreate, db: AsyncSession = Depends(get_db)):
    user = await user_service.register(db, body)
    return ok(data=user.model_dump(mode="json"))


@router.post("/login")
async def login(body: UserLogin, db: AsyncSession = Depends(get_db)):
    data = await user_service.login(db, body)
    return ok(data=data.model_dump(mode="json"))


@router.get("/me")
async def me(current: User = Depends(get_current_user)):
    return ok(data=UserPublic.model_validate(current).model_dump(mode="json"))
