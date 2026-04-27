from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class MessagePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    conversation_id: int
    role: str
    content: str
    sources: list[Any] | None = None
    created_at: datetime

    @classmethod
    def from_orm_msg(cls, msg: Any) -> "MessagePublic":
        return cls(
            id=msg.id,
            conversation_id=msg.conversation_id,
            role=msg.role,
            content=msg.content,
            sources=msg.sources_json,
            created_at=msg.created_at,
        )


class ConversationPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    status: str
    created_at: datetime
    updated_at: datetime
    ticket_id: int | None = None
    ticket_status: str | None = None

    @classmethod
    def from_orm_conv(cls, conv: Any) -> "ConversationPublic":
        ticket_id = None
        ticket_status = None
        if conv.ticket:
            ticket_id = conv.ticket.id
            ticket_status = conv.ticket.status
        return cls(
            id=conv.id,
            title=conv.title,
            status=conv.status,
            created_at=conv.created_at,
            updated_at=conv.updated_at,
            ticket_id=ticket_id,
            ticket_status=ticket_status,
        )


class ConversationDetail(BaseModel):
    conversation: ConversationPublic
    messages: list[MessagePublic]
