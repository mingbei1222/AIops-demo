from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.db.models import Conversation, Message, Ticket


class ConversationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: int) -> Conversation:
        conv = Conversation(user_id=user_id, title="", status="active")
        self.db.add(conv)
        await self.db.flush()
        await self.db.refresh(conv)
        return conv

    async def get_by_id(self, conv_id: int, user_id: int) -> Conversation | None:
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.ticket), selectinload(Conversation.messages))
            .where(Conversation.id == conv_id, Conversation.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id_any_user(self, conv_id: int) -> Conversation | None:
        """不限 user_id，供内部业务使用（如消息写入）。"""
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.ticket))
            .where(Conversation.id == conv_id)
        )
        return result.scalar_one_or_none()

    async def list_page(
        self,
        user_id: int,
        page: int,
        page_size: int,
        q: str | None = None,
    ) -> tuple[list[Conversation], int]:
        base = (
            select(Conversation)
            .options(selectinload(Conversation.ticket))
            .where(Conversation.user_id == user_id)
        )
        if q:
            base = base.where(Conversation.title.ilike(f"%{q}%"))

        total_q = await self.db.execute(
            select(func.count()).select_from(base.subquery())
        )
        total = int(total_q.scalar_one())

        result = await self.db.execute(
            base.order_by(Conversation.updated_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return list(result.scalars().all()), total

    async def delete(self, conv: Conversation) -> None:
        await self.db.delete(conv)
        await self.db.flush()

    async def update_title(self, conv: Conversation, title: str) -> None:
        conv.title = title
        await self.db.flush()

    async def update_status(self, conv: Conversation, status: str) -> None:
        conv.status = status
        await self.db.flush()


class MessageRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(
        self,
        conversation_id: int,
        role: str,
        content: str,
        sources_json: list | None = None,
    ) -> Message:
        msg = Message(
            conversation_id=conversation_id,
            role=role,
            content=content,
            sources_json=sources_json,
        )
        self.db.add(msg)
        await self.db.flush()
        await self.db.refresh(msg)
        return msg

    async def list_by_conversation(self, conversation_id: int) -> list[Message]:
        result = await self.db.execute(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.id)
        )
        return list(result.scalars().all())
