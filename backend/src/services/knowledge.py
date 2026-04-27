from sqlalchemy.ext.asyncio import AsyncSession

from src.core.exceptions import AppError
from src.core.paths import UPLOAD_DIR
from src.models.knowledge import KnowledgeDocumentPublic
from src.repositories.knowledge import KnowledgeDocumentRepository
from src.services.ingestion import PROGRESS_KEYS, enqueue_ingestion


def _serialize_doc(d) -> dict:
    return KnowledgeDocumentPublic.model_validate(d).model_dump(mode="json")


class KnowledgeDocumentService:
    MAX_UPLOAD = 10 * 1024 * 1024

    async def list_documents(
        self, db: AsyncSession, *, page: int, page_size: int
    ) -> tuple[list[dict], int]:
        repo = KnowledgeDocumentRepository(db)
        rows, total = await repo.list_page(page, page_size)
        items = [_serialize_doc(r) for r in rows]
        return items, total

    async def upload_document(
        self,
        db: AsyncSession,
        *,
        filename: str,
        raw: bytes,
    ) -> dict:
        if not filename.lower().endswith(".md"):
            raise AppError("仅支持 .md 格式文件", 400)
        if len(raw) > self.MAX_UPLOAD:
            raise AppError("文件超过 10MB 限制", 400)
        repo = KnowledgeDocumentRepository(db)
        pending = {k: "pending" for k in PROGRESS_KEYS}
        doc = await repo.create_placeholder(filename=filename, ingest_progress=pending)
        doc_id = doc.id
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        path = UPLOAD_DIR / f"{doc_id}.md"
        path.write_bytes(raw)
        await db.commit()
        await db.refresh(doc)
        enqueue_ingestion(doc_id)
        return {
            "id": doc_id,
            "filename": filename,
            "status": "processing",
            "uploaded_at": _serialize_doc(doc)["uploaded_at"],
        }

    async def get_status(self, db: AsyncSession, doc_id: int) -> dict:
        repo = KnowledgeDocumentRepository(db)
        doc = await repo.get_by_id(doc_id)
        if not doc:
            raise AppError("文档不存在", 404)
        prog = doc.ingest_progress or {}
        return {
            "id": doc.id,
            "filename": doc.filename,
            "status": doc.status,
            "progress": {
                "vector": prog.get("vector", "pending"),
                "keyword": prog.get("keyword", "pending"),
                "metadata": prog.get("metadata", "pending"),
                "qa": prog.get("qa", "pending"),
            },
            "chunk_count": doc.chunk_count,
            "qa_pair_count": doc.qa_pair_count,
        }

    async def delete_document(self, db: AsyncSession, doc_id: int) -> None:
        repo = KnowledgeDocumentRepository(db)
        ok = await repo.delete_by_id(doc_id)
        if not ok:
            raise AppError("文档不存在", 404)
        p = UPLOAD_DIR / f"{doc_id}.md"
        if p.is_file():
            p.unlink()


knowledge_document_service = KnowledgeDocumentService()
