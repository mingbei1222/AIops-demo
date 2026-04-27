"""
B02 验收用：按角色保护的探针接口。后续业务路由复用 deps.require_roles 即可，本模块可删或仅测试环境启用。
"""

from fastapi import APIRouter, Depends

from src.api.deps import require_roles
from src.core.constants import ROLE_ADMIN, ROLE_AGENT, ROLE_EMPLOYEE
from src.core.responses import ok
from src.db.models import User

router = APIRouter(prefix="/api/preflight", tags=["preflight"])


@router.get("/employee")
async def preflight_employee(user: User = Depends(require_roles(ROLE_EMPLOYEE))):
    return ok(data={"role": user.role, "username": user.username})


@router.get("/agent")
async def preflight_agent(user: User = Depends(require_roles(ROLE_AGENT))):
    return ok(data={"role": user.role, "username": user.username})


@router.get("/admin")
async def preflight_admin(user: User = Depends(require_roles(ROLE_ADMIN))):
    return ok(data={"role": user.role, "username": user.username})


@router.get("/agent-or-admin")
async def preflight_agent_or_admin(
    user: User = Depends(require_roles(ROLE_AGENT, ROLE_ADMIN)),
):
    return ok(data={"role": user.role, "username": user.username})
