from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AppError
from src.models.conversation import ConversationDetail, ConversationPublic, MessagePublic
from src.repositories.conversation import ConversationRepository, MessageRepository


class ConversationService:

    async def list_conversations(
        self,
        db: AsyncSession,
        *,
        user_id: int,
        page: int,
        page_size: int,
        q: str | None = None,
    ) -> tuple[list[dict], int]:
        repo = ConversationRepository(db)
        rows, total = await repo.list_page(user_id, page, page_size, q)
        items = [ConversationPublic.from_orm_conv(r).model_dump(mode="json") for r in rows]
        return items, total

    async def create_conversation(self, db: AsyncSession, *, user_id: int) -> dict:
        repo = ConversationRepository(db)
        conv = await repo.create(user_id)
        await db.commit()
        await db.refresh(conv)
        return {
            "id": conv.id,
            "title": conv.title,
            "status": conv.status,
            "created_at": conv.created_at.isoformat(),
            "updated_at": conv.updated_at.isoformat(),
            "ticket_id": None,
            "ticket_status": None,
        }

    async def get_conversation_with_messages(
        self, db: AsyncSession, *, conv_id: int, user_id: int
    ) -> dict:
        repo = ConversationRepository(db)
        conv = await repo.get_by_id(conv_id, user_id)
        if not conv:
            raise AppError("对话不存在", 404)
        messages = [MessagePublic.from_orm_msg(m).model_dump(mode="json") for m in conv.messages]
        return ConversationDetail(
            conversation=ConversationPublic.from_orm_conv(conv),
            messages=[MessagePublic.from_orm_msg(m) for m in conv.messages],
        ).model_dump(mode="json")

    async def delete_conversation(
        self, db: AsyncSession, *, conv_id: int, user_id: int
    ) -> None:
        repo = ConversationRepository(db)
        conv = await repo.get_by_id(conv_id, user_id)
        if not conv:
            raise AppError("对话不存在", 404)
        if conv.ticket and conv.ticket.status == "processing":
            raise AppError("工单处理中，无法删除对话", 400)
        await repo.delete(conv)
        await db.commit()


conversation_service = ConversationService()
