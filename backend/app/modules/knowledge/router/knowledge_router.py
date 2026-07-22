"""
Knowledge Base Router
Endpoints under /api/v1/knowledge/

All authenticated staff — read access to documents, chunks, search.
Admin / ops_manager — full CRUD.

Documents:
  GET    /documents/                  → list documents
  POST   /documents/                  → create document (admin/manager)
  GET    /documents/{doc_id}          → get document
  PATCH  /documents/{doc_id}          → update document (admin/manager)
  DELETE /documents/{doc_id}          → delete document (admin only)

Chunks:
  GET    /chunks/                     → list chunks (filterable)
  POST   /documents/{doc_id}/chunks   → add chunk to document (admin/manager)
  GET    /chunks/{chunk_id}           → get chunk
  PATCH  /chunks/{chunk_id}           → update chunk (admin/manager)
  DELETE /chunks/{chunk_id}           → delete chunk (admin only)

Search:
  POST   /search                      → keyword search (RAG-ready interface)
"""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import (
    get_current_user,
    get_db,
    require_admin,
    require_any_staff,
    require_manager,
)
from app.modules.knowledge.schemas.knowledge_schemas import (
    ChunkListResponse,
    ChunkResponse,
    CreateChunkRequest,
    CreateDocumentRequest,
    DocumentListResponse,
    DocumentResponse,
    SemanticSearchRequest,
    SemanticSearchResponse,
    UpdateChunkRequest,
    UpdateDocumentRequest,
)
from app.modules.knowledge.services.knowledge_service import KnowledgeService
from app.schemas.response import SANOResponse

router = APIRouter()


# -------------------------------------------------------
# Documents
# -------------------------------------------------------

@router.get(
    "/documents/",
    response_model=SANOResponse[DocumentListResponse],
    summary="List knowledge documents",
    tags=["Knowledge Base"],
)
async def list_documents(
    request: Request,
    source_type: Optional[str] = Query(None),
    status_filter: Optional[str] = Query(None, alias="status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    result = await svc.list_documents(
        source_type=source_type, status=status_filter, page=page, page_size=page_size
    )
    return SANOResponse.ok(data=result, message="Documents retrieved.",
                           request_id=getattr(request.state, "request_id", None))


@router.post(
    "/documents/",
    response_model=SANOResponse[DocumentResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a knowledge document (admin / ops_manager)",
    tags=["Knowledge Base"],
)
async def create_document(
    body: CreateDocumentRequest,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    doc = await svc.create_document(body, current_user)
    return SANOResponse.ok(data=doc, message="Document created.",
                           request_id=getattr(request.state, "request_id", None))


@router.get(
    "/documents/{doc_id}",
    response_model=SANOResponse[DocumentResponse],
    summary="Get a knowledge document",
    tags=["Knowledge Base"],
)
async def get_document(
    doc_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    doc = await svc.get_document(doc_id)
    return SANOResponse.ok(data=doc, message="Document retrieved.",
                           request_id=getattr(request.state, "request_id", None))


@router.patch(
    "/documents/{doc_id}",
    response_model=SANOResponse[DocumentResponse],
    summary="Update a knowledge document (admin / ops_manager)",
    tags=["Knowledge Base"],
)
async def update_document(
    doc_id: uuid.UUID,
    body: UpdateDocumentRequest,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    doc = await svc.update_document(doc_id, body)
    return SANOResponse.ok(data=doc, message="Document updated.",
                           request_id=getattr(request.state, "request_id", None))


@router.delete(
    "/documents/{doc_id}",
    response_model=SANOResponse[dict],
    summary="Delete a knowledge document (admin only)",
    tags=["Knowledge Base"],
)
async def delete_document(
    doc_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    await svc.delete_document(doc_id)
    return SANOResponse.ok(data={"deleted": str(doc_id)}, message="Document deleted.",
                           request_id=getattr(request.state, "request_id", None))


# -------------------------------------------------------
# Chunks
# -------------------------------------------------------

@router.get(
    "/chunks/",
    response_model=SANOResponse[ChunkListResponse],
    summary="List knowledge chunks",
    tags=["Knowledge Base"],
)
async def list_chunks(
    request: Request,
    document_id: Optional[uuid.UUID] = Query(None),
    source_type: Optional[str] = Query(None),
    active_only: bool = Query(True),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    result = await svc.list_chunks(
        document_id=document_id, source_type=source_type,
        active_only=active_only, page=page, page_size=page_size,
    )
    return SANOResponse.ok(data=result, message="Chunks retrieved.",
                           request_id=getattr(request.state, "request_id", None))


@router.post(
    "/documents/{doc_id}/chunks",
    response_model=SANOResponse[ChunkResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Add a chunk to a document (admin / ops_manager)",
    tags=["Knowledge Base"],
)
async def create_chunk(
    doc_id: uuid.UUID,
    body: CreateChunkRequest,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    chunk = await svc.create_chunk(doc_id, body, current_user)
    return SANOResponse.ok(data=chunk, message="Chunk created.",
                           request_id=getattr(request.state, "request_id", None))


@router.get(
    "/chunks/{chunk_id}",
    response_model=SANOResponse[ChunkResponse],
    summary="Get a knowledge chunk",
    tags=["Knowledge Base"],
)
async def get_chunk(
    chunk_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    chunk = await svc.get_chunk(chunk_id)
    return SANOResponse.ok(data=chunk, message="Chunk retrieved.",
                           request_id=getattr(request.state, "request_id", None))


@router.patch(
    "/chunks/{chunk_id}",
    response_model=SANOResponse[ChunkResponse],
    summary="Update a chunk (admin / ops_manager)",
    tags=["Knowledge Base"],
)
async def update_chunk(
    chunk_id: uuid.UUID,
    body: UpdateChunkRequest,
    request: Request,
    current_user=Depends(require_manager),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    chunk = await svc.update_chunk(chunk_id, body)
    return SANOResponse.ok(data=chunk, message="Chunk updated.",
                           request_id=getattr(request.state, "request_id", None))


@router.delete(
    "/chunks/{chunk_id}",
    response_model=SANOResponse[dict],
    summary="Delete a chunk (admin only)",
    tags=["Knowledge Base"],
)
async def delete_chunk(
    chunk_id: uuid.UUID,
    request: Request,
    current_user=Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    await svc.delete_chunk(chunk_id)
    return SANOResponse.ok(data={"deleted": str(chunk_id)}, message="Chunk deleted.",
                           request_id=getattr(request.state, "request_id", None))


# -------------------------------------------------------
# RAG-ready search
# -------------------------------------------------------

@router.post(
    "/search",
    response_model=SANOResponse[SemanticSearchResponse],
    summary="Search knowledge base (keyword now, vector later)",
    tags=["Knowledge Base"],
)
async def search_knowledge(
    body: SemanticSearchRequest,
    request: Request,
    current_user=Depends(require_any_staff),
    db: AsyncSession = Depends(get_db),
):
    svc = KnowledgeService(db)
    result = await svc.search(body)
    return SANOResponse.ok(data=result, message="Search complete.",
                           request_id=getattr(request.state, "request_id", None))
