from typing import Annotated

from fastapi import Depends, HTTPException, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.constants import ALL_ROLES
from src.core.security import parse_token_user_id
from src.db.models import User
from src.db.session import get_db
from src.repositories.user import UserRepository

bearer_scheme = HTTPBearer(auto_error=True)
bearer_optional = HTTPBearer(auto_error=False)


async def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    try:
        uid = parse_token_user_id(creds.credentials)
    except ValueError:
        raise HTTPException(status_code=401, detail="无效的 Token") from None
    repo = UserRepository(db)
    user = await repo.get_by_id(uid)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    return user


async def get_sse_user(
    request: Request,
    token: str | None = Query(
        None,
        description="浏览器 EventSource 无法设置 Header 时传入 access_token",
    ),
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_optional),
    db: AsyncSession = Depends(get_db),
) -> User:
    """供 GET /api/sse/connect：支持 Bearer 与 query token。"""
    raw: str | None = None
    if creds is not None and creds.credentials:
        raw = creds.credentials
    elif token:
        raw = token
    else:
        h = request.headers.get("authorization") or request.headers.get("Authorization")
        if h and h.lower().startswith("bearer "):
            raw = h[7:].strip()
    if not raw:
        raise HTTPException(
            status_code=401,
            detail="未登录：Token 为空或未传递。请先 export TOKEN=<access_token>，或使用 ?token=<access_token>",
        )
    try:
        uid = parse_token_user_id(raw)
    except ValueError:
        raise HTTPException(status_code=401, detail="无效的 Token") from None
    repo = UserRepository(db)
    user = await repo.get_by_id(uid)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="账号已被禁用")
    return user


async def get_current_user_optional(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_optional),
    db: AsyncSession = Depends(get_db),
) -> User | None:
    """未带 Authorization 或 Token 无效时返回 None，不抛错（供可选登录场景）。"""
    if not creds:
        return None
    try:
        uid = parse_token_user_id(creds.credentials)
    except ValueError:
        return None
    repo = UserRepository(db)
    user = await repo.get_by_id(uid)
    if not user or not user.is_active:
        return None
    return user


def require_roles(*allowed_roles: str):
    """
    依赖工厂：仅允许指定角色访问。用法：
        user: User = Depends(require_roles(ROLE_ADMIN))
        user: User = Depends(require_roles(ROLE_ADMIN, ROLE_AGENT))
    """
    allowed = frozenset(allowed_roles)
    unknown = allowed - ALL_ROLES
    if unknown:
        raise ValueError(f"未知角色: {unknown}")

    async def _dep(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed:
            raise HTTPException(status_code=403, detail="无权限访问此资源")
        return user

    return _dep


CurrentUser = Annotated[User, Depends(get_current_user)]
