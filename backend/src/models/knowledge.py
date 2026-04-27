from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class KnowledgeDocumentPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    status: str
    chunk_count: int = 0
    qa_pair_count: int = 0
    uploaded_at: datetime | None = None
