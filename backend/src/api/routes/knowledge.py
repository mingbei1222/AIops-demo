import os

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from src.api.deps import require_roles
from src.core.constants import ROLE_ADMIN
from src.core.responses import ok, paginated
from src.db.models import User
from src.db.session import get_db
from src.services.knowledge import knowledge_document_service

router = APIRouter(prefix="/api/knowledge", tags=["knowledge"])


@router.post("/documents")
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(ROLE_ADMIN)),
):
    raw = await file.read()
    name = os.path.basename(file.filename or "document.md") or "document.md"
    data = await knowledge_document_service.upload_document(
        db, filename=name, raw=raw,
    )
    return ok(data=data)


@router.get("/documents/{document_id}/status")
async def document_status(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(ROLE_ADMIN)),
):
    data = await knowledge_document_service.get_status(db, document_id)
    return ok(data=data)


@router.get("/documents")
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(ROLE_ADMIN)),
):
    items, total = await knowledge_document_service.list_documents(
        db, page=page, page_size=page_size
    )
    return paginated(items, total=total, page=page, page_size=page_size)


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
    _user: User = Depends(require_roles(ROLE_ADMIN)),
):
    await knowledge_document_service.delete_document(db, document_id)
    return ok(data=None)
