"""知识库四路入库：向量、关键词(FTS)、元数据、QA（并发）。"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

import numpy as np
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.paths import UPLOAD_DIR
from src.db.models import KnowledgeChunk, KnowledgeQAPair
from src.db.session import async_session
from src.integrations import bailian
from src.md_chunking import chunk_markdown
from src.repositories.knowledge import fts_clear_document, fts_insert_chunk
from src.repositories.knowledge import KnowledgeDocumentRepository

logger = logging.getLogger(__name__)

PROGRESS_KEYS = ("vector", "keyword", "metadata", "qa")
MAX_CHARS = 2000

_progress_locks: dict[int, asyncio.Lock] = {}
_ingestion_queue: asyncio.Queue[int] | None = None
_worker_task: asyncio.Task | None = None


def _doc_lock(doc_id: int) -> asyncio.Lock:
    if doc_id not in _progress_locks:
        _progress_locks[doc_id] = asyncio.Lock()
    return _progress_locks[doc_id]


def _pack_embedding(vec: list[float]) -> bytes:
    return np.array(vec, dtype=np.float32).tobytes()


async def _merge_progress(
    db: AsyncSession, doc_id: int, key: str, value: str
) -> None:
    async with _doc_lock(doc_id):
        repo = KnowledgeDocumentRepository(db)
        doc = await repo.get_by_id(doc_id)
        if not doc:
            return
        p = dict(doc.ingest_progress or {})
        p[key] = value
        doc.ingest_progress = p
        await db.commit()


async def _force_fail(document_id: int) -> None:
    """Safety net: mark all pipelines as failed."""
    try:
        async with async_session() as db:
            repo = KnowledgeDocumentRepository(db)
            doc = await repo.get_by_id(document_id)
            if doc and doc.status == "processing":
                doc.ingest_progress = {k: "failed" for k in PROGRESS_KEYS}
                doc.status = "failed"
                await db.commit()
    except Exception:
        logger.exception("_force_fail 也失败了")


def enqueue_ingestion(document_id: int) -> None:
    """将入库任务加入串行队列，由单个 worker 依次处理。"""
    global _ingestion_queue, _worker_task
    loop = asyncio.get_event_loop()
    if _ingestion_queue is None:
        _ingestion_queue = asyncio.Queue()
    if _worker_task is None or _worker_task.done():
        _worker_task = loop.create_task(_ingestion_worker())
    _ingestion_queue.put_nowait(document_id)


async def _ingestion_worker() -> None:
    """从队列中逐个取出文档执行入库，确保串行。"""
    while True:
        try:
            doc_id = await asyncio.wait_for(_ingestion_queue.get(), timeout=60)
        except asyncio.TimeoutError:
            break
        try:
            await run_ingestion(doc_id)
        except Exception:
            logger.exception(f"入库 worker 异常: doc_id={doc_id}")
            await _force_fail(doc_id)
        finally:
            _ingestion_queue.task_done()


async def run_ingestion(document_id: int) -> None:
    path = UPLOAD_DIR / f"{document_id}.md"

    if not settings.dashscope_api_key or not settings.dashscope_api_key.strip():
        async with async_session() as db:
            repo = KnowledgeDocumentRepository(db)
            doc = await repo.get_by_id(document_id)
            if doc:
                doc.ingest_progress = {k: "failed" for k in PROGRESS_KEYS}
                doc.status = "failed"
                await db.commit()
        logger.warning("DASHSCOPE_API_KEY 未配置，跳过入库")
        return

    if not path.is_file():
        async with async_session() as db:
            repo = KnowledgeDocumentRepository(db)
            doc = await repo.get_by_id(document_id)
            if doc:
                doc.ingest_progress = {k: "failed" for k in PROGRESS_KEYS}
                doc.status = "failed"
                await db.commit()
        logger.error(f"上传文件不存在: {path}")
        return

    raw = path.read_text(encoding="utf-8")
    pieces = chunk_markdown(raw)
    if not pieces:
        pieces = [{"content": raw[:MAX_CHARS], "heading_path": ""}]

    async with async_session() as db:
        repo = KnowledgeDocumentRepository(db)
        doc = await repo.get_by_id(document_id)
        if not doc:
            return
        doc.ingest_progress = {k: "processing" for k in PROGRESS_KEYS}
        await db.commit()

    async with async_session() as db:
        doc = await KnowledgeDocumentRepository(db).get_by_id(document_id)
        if not doc:
            return
        for p in pieces:
            content = p["content"]
            tc = max(1, len(content) // 4)
            row = KnowledgeChunk(
                document_id=document_id,
                content=content,
                heading_path=p.get("heading_path") or "",
                token_count=tc,
            )
            db.add(row)
        await db.flush()
        doc.chunk_count = len(pieces)
        await db.commit()

    try:
        results = await asyncio.gather(
            _pipeline_vector(document_id),
            _pipeline_keyword(document_id),
            _pipeline_metadata(document_id),
            _pipeline_qa(document_id, raw),
            return_exceptions=True,
        )
        for i, r in enumerate(results):
            if isinstance(r, Exception):
                logger.error(f"管道 {PROGRESS_KEYS[i]} 异常: {r}")
    except Exception:
        logger.exception(f"asyncio.gather 异常: doc_id={document_id}")
    finally:
        async with async_session() as db:
            repo = KnowledgeDocumentRepository(db)
            doc = await repo.get_by_id(document_id)
            if not doc:
                return
            p = dict(doc.ingest_progress or {})
            for k in PROGRESS_KEYS:
                if p.get(k) not in ("completed", "failed"):
                    p[k] = "failed"
            doc.ingest_progress = p
            core_ok = all(p.get(k) == "completed" for k in ("vector", "keyword", "metadata"))
            doc.status = "completed" if core_ok else "failed"
            r = await db.execute(
                select(func.count(KnowledgeChunk.id)).where(
                    KnowledgeChunk.document_id == document_id
                )
            )
            doc.chunk_count = int(r.scalar_one())
            r2 = await db.execute(
                select(func.count(KnowledgeQAPair.id)).where(
                    KnowledgeQAPair.document_id == document_id
                )
            )
            doc.qa_pair_count = int(r2.scalar_one())
            await db.commit()
            logger.info(
                f"入库完成: doc_id={document_id} status={doc.status} "
                f"chunks={doc.chunk_count} qa={doc.qa_pair_count}"
            )


async def _pipeline_vector(document_id: int) -> None:
    try:
        async with async_session() as db:
            result = await db.execute(
                select(KnowledgeChunk).where(KnowledgeChunk.document_id == document_id)
            )
            rows = list(result.scalars().all())
            if not rows:
                await _merge_progress(db, document_id, "vector", "completed")
                return
            texts = [r.content for r in rows]
            embs = bailian.embed_texts(texts)
            for r, e in zip(rows, embs):
                r.embedding = _pack_embedding(e)
            await db.commit()
        async with async_session() as db:
            await _merge_progress(db, document_id, "vector", "completed")
    except Exception:
        logger.exception(f"vector pipeline 失败: doc_id={document_id}")
        try:
            async with async_session() as db:
                await _merge_progress(db, document_id, "vector", "failed")
        except Exception:
            logger.exception("标记 vector failed 也失败了")


async def _pipeline_keyword(document_id: int) -> None:
    try:
        async with async_session() as db:
            await fts_clear_document(db, document_id)
            result = await db.execute(
                select(KnowledgeChunk).where(KnowledgeChunk.document_id == document_id)
            )
            rows = list(result.scalars().all())
            for r in rows:
                await fts_insert_chunk(
                    db,
                    content=r.content,
                    chunk_id=r.id,
                    document_id=document_id,
                )
            await db.commit()
        async with async_session() as db:
            await _merge_progress(db, document_id, "keyword", "completed")
    except Exception:
        logger.exception(f"keyword pipeline 失败: doc_id={document_id}")
        try:
            async with async_session() as db:
                await _merge_progress(db, document_id, "keyword", "failed")
        except Exception:
            logger.exception("标记 keyword failed 也失败了")


async def _pipeline_metadata(document_id: int) -> None:
    try:
        async with async_session() as db:
            result = await db.execute(
                select(KnowledgeChunk).where(KnowledgeChunk.document_id == document_id)
            )
            rows = list(result.scalars().all())
            for r in rows:
                r.meta_json = {
                    "heading_path": r.heading_path,
                    "chars": len(r.content),
                }
            await db.commit()
        async with async_session() as db:
            await _merge_progress(db, document_id, "metadata", "completed")
    except Exception:
        logger.exception(f"metadata pipeline 失败: doc_id={document_id}")
        try:
            async with async_session() as db:
                await _merge_progress(db, document_id, "metadata", "failed")
        except Exception:
            logger.exception("标记 metadata failed 也失败了")


async def _pipeline_qa(document_id: int, full_markdown: str) -> None:
    try:
        pairs = bailian.extract_qa_pairs(full_markdown)
        if not pairs:
            async with async_session() as db:
                await _merge_progress(db, document_id, "qa", "completed")
            return
        qs = [p["question"] for p in pairs]
        q_embs = bailian.embed_texts(qs)
        async with async_session() as db:
            for p, emb in zip(pairs, q_embs):
                row = KnowledgeQAPair(
                    document_id=document_id,
                    question=p["question"],
                    answer=p["answer"],
                    q_embedding=_pack_embedding(emb),
                )
                db.add(row)
            await db.commit()
        async with async_session() as db:
            await _merge_progress(db, document_id, "qa", "completed")
    except Exception:
        logger.exception(f"qa pipeline 失败: doc_id={document_id}")
        try:
            async with async_session() as db:
                await _merge_progress(db, document_id, "qa", "failed")
        except Exception:
            logger.exception("标记 qa failed 也失败了")
