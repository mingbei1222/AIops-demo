from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import require_roles
from src.core.constants import ROLE_EMPLOYEE
from src.db.models import User
from src.core.responses import ok, paginated
from src.db.session import get_db
from src.services.conversation import conversation_service

router = APIRouter(prefix="/api/conversations", tags=["conversations"])


@router.get("")
async def list_conversations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    q: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(ROLE_EMPLOYEE)),
):
    items, total = await conversation_service.list_conversations(
        db, user_id=current_user.id, page=page, page_size=page_size, q=q
    )
    return paginated(items, total=total, page=page, page_size=page_size)


@router.post("")
async def create_conversation(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(ROLE_EMPLOYEE)),
):
    data = await conversation_service.create_conversation(db, user_id=current_user.id)
    return ok(data=data)


@router.get("/{conversation_id}/messages")
async def get_messages(
    conversation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(ROLE_EMPLOYEE)),
):
    data = await conversation_service.get_conversation_with_messages(
        db, conv_id=conversation_id, user_id=current_user.id
    )
    return ok(data=data)


@router.delete("/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles(ROLE_EMPLOYEE)),
):
    await conversation_service.delete_conversation(
        db, conv_id=conversation_id, user_id=current_user.id
    )
    return ok(data=None)
