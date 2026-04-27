from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AppError
from src.core.security import create_access_token, verify_password, hash_password
from src.db.models import User
from src.models.user import UserCreate, UserLogin, UserPublic, LoginResponseData
from src.repositories.user import UserRepository


def _to_public(u: User) -> UserPublic:
    topics = u.frequent_topics
    if topics is not None and not isinstance(topics, list):
        topics = list(topics) if topics else None
    return UserPublic(
        id=u.id,
        username=u.username,
        role=u.role,
        is_active=u.is_active,
        department=u.department,
        position=u.position,
        frequent_topics=topics,
        created_at=u.created_at,
    )


class UserService:
    async def register(self, db: AsyncSession, body: UserCreate) -> UserPublic:
        repo = UserRepository(db)
        if await repo.get_by_username(body.username):
            raise AppError("用户名已存在", 400)
        hashed = hash_password(body.password)
        user = await repo.create(
            username=body.username,
            hashed_password=hashed,
            role=body.role,
        )
        return _to_public(user)

    async def login(self, db: AsyncSession, body: UserLogin) -> LoginResponseData:
        repo = UserRepository(db)
        user = await repo.get_by_username(body.username)
        if not user or not verify_password(body.password, user.hashed_password):
            raise AppError("用户名或密码错误", 401)
        if not user.is_active:
            raise AppError("账号已被禁用", 403)
        token = create_access_token(user_id=user.id, username=user.username)
        return LoginResponseData(
            access_token=token,
            token_type="bearer",
            user=_to_public(user),
        )


user_service = UserService()
