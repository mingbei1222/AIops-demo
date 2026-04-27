from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.models import KnowledgeChunk, KnowledgeDocument, KnowledgeQAPair


class KnowledgeDocumentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_placeholder(
        self, *, filename: str, ingest_progress: dict[str, str]
    ) -> KnowledgeDocument:
        doc = KnowledgeDocument(
            filename=filename,
            status="processing",
            chunk_count=0,
            qa_pair_count=0,
            ingest_progress=ingest_progress,
        )
        self.db.add(doc)
        await self.db.flush()
        await self.db.refresh(doc)
        return doc

    async def get_by_id(self, doc_id: int) -> KnowledgeDocument | None:
        result = await self.db.execute(
            select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        )
        return result.scalar_one_or_none()

    async def list_page(self, page: int, page_size: int) -> tuple[list[KnowledgeDocument], int]:
        total_q = await self.db.execute(select(func.count(KnowledgeDocument.id)))
        total = int(total_q.scalar_one())

        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(KnowledgeDocument)
            .order_by(KnowledgeDocument.uploaded_at.desc())
            .offset(offset)
            .limit(page_size)
        )
        rows = list(result.scalars().all())
        return rows, total

    async def delete_by_id(self, doc_id: int) -> bool:
        doc = await self.get_by_id(doc_id)
        if not doc:
            return False
        await fts_clear_document(self.db, doc_id)
        await self.db.execute(delete(KnowledgeQAPair).where(KnowledgeQAPair.document_id == doc_id))
        await self.db.execute(delete(KnowledgeChunk).where(KnowledgeChunk.document_id == doc_id))
        await self.db.execute(delete(KnowledgeDocument).where(KnowledgeDocument.id == doc_id))
        await self.db.flush()
        return True


async def fts_clear_document(db: AsyncSession, document_id: int) -> None:
    await db.execute(
        text("DELETE FROM knowledge_chunks_fts WHERE document_id = :d"),
        {"d": document_id},
    )


async def fts_insert_chunk(
    db: AsyncSession, *, content: str, chunk_id: int, document_id: int
) -> None:
    await db.execute(
        text(
            "INSERT INTO knowledge_chunks_fts (content, chunk_id, document_id) "
            "VALUES (:content, :cid, :did)"
        ),
        {"content": content, "cid": chunk_id, "did": document_id},
    )
