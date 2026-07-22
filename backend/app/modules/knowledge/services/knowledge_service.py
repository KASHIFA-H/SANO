"""
Knowledge Base Service
Business logic for document and chunk management.
Provides a RAG-ready search interface (keyword now, vector later).
"""

import json
import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.core.logger import get_logger
from app.modules.knowledge.models.knowledge_chunk import KnowledgeChunk
from app.modules.knowledge.models.knowledge_document import KnowledgeDocument
from app.modules.knowledge.repositories.knowledge_repository import KnowledgeRepository
from app.modules.knowledge.schemas.knowledge_schemas import (
    ChunkListResponse,
    ChunkResponse,
    CreateChunkRequest,
    CreateDocumentRequest,
    DocumentListResponse,
    DocumentResponse,
    SearchResultItem,
    SemanticSearchRequest,
    SemanticSearchResponse,
    UpdateChunkRequest,
    UpdateDocumentRequest,
)
from app.modules.users.models.user import User

logger = get_logger(__name__)


class KnowledgeService:
    def __init__(self, db: AsyncSession) -> None:
        self._repo = KnowledgeRepository(db)

    # -------------------------------------------------------
    # Documents — CRUD
    # -------------------------------------------------------

    async def list_documents(
        self,
        source_type: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> DocumentListResponse:
        docs, total = await self._repo.list_documents(
            source_type=source_type, status=status, page=page, page_size=page_size
        )
        return DocumentListResponse(
            items=[DocumentResponse.from_orm(d) for d in docs],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if page_size else 0,
        )

    async def get_document(self, doc_id: uuid.UUID) -> DocumentResponse:
        doc = await self._repo.get_document(doc_id)
        if not doc:
            raise NotFoundError(f"Document {doc_id} not found.")
        return DocumentResponse.from_orm(doc)

    async def create_document(
        self, data: CreateDocumentRequest, current_user: User
    ) -> DocumentResponse:
        doc = KnowledgeDocument(
            title=data.title,
            description=data.description,
            source_type=data.source_type,
            source_url=data.source_url,
            status="pending",
            chunk_count=0,
            uploaded_by_id=current_user.id,
        )
        created = await self._repo.create_document(doc)
        logger.info(f"Document created: '{created.title}' by {current_user.username}")
        return DocumentResponse.from_orm(created)

    async def update_document(
        self, doc_id: uuid.UUID, data: UpdateDocumentRequest
    ) -> DocumentResponse:
        doc = await self._repo.get_document(doc_id)
        if not doc:
            raise NotFoundError(f"Document {doc_id} not found.")
        updates = data.model_dump(exclude_none=True)
        # If marking as indexed, stamp the timestamp
        if updates.get("status") == "indexed" and not doc.indexed_at:
            updates["indexed_at"] = datetime.now(timezone.utc)
        updated = await self._repo.update_document(doc, **updates)
        return DocumentResponse.from_orm(updated)

    async def delete_document(self, doc_id: uuid.UUID) -> None:
        doc = await self._repo.get_document(doc_id)
        if not doc:
            raise NotFoundError(f"Document {doc_id} not found.")
        await self._repo.delete_document(doc)
        logger.info(f"Document deleted: {doc_id}")

    # -------------------------------------------------------
    # Chunks — CRUD
    # -------------------------------------------------------

    async def list_chunks(
        self,
        document_id: Optional[uuid.UUID] = None,
        source_type: Optional[str] = None,
        active_only: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> ChunkListResponse:
        chunks, total = await self._repo.list_chunks(
            document_id=document_id,
            source_type=source_type,
            active_only=active_only,
            page=page,
            page_size=page_size,
        )
        return ChunkListResponse(
            items=[ChunkResponse.from_orm(c) for c in chunks],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=math.ceil(total / page_size) if page_size else 0,
        )

    async def get_chunk(self, chunk_id: uuid.UUID) -> ChunkResponse:
        chunk = await self._repo.get_chunk(chunk_id)
        if not chunk:
            raise NotFoundError(f"Chunk {chunk_id} not found.")
        return ChunkResponse.from_orm(chunk)

    async def create_chunk(
        self,
        doc_id: uuid.UUID,
        data: CreateChunkRequest,
        current_user: User,
    ) -> ChunkResponse:
        # Verify document exists
        doc = await self._repo.get_document(doc_id)
        if not doc:
            raise NotFoundError(f"Document {doc_id} not found.")

        chunk = KnowledgeChunk(
            document_id=doc_id,
            source_name=doc.title,
            source_type=doc.source_type,
            content_text=data.content_text,
            page_number=data.page_number,
            chunk_index=data.chunk_index,
            metadata_json=json.dumps(data.metadata) if data.metadata else None,
            ingested_by_id=current_user.id,
            is_active=True,
        )
        created = await self._repo.create_chunk(chunk)

        # Update document chunk count
        new_count = await self._repo.count_chunks_for_document(doc_id)
        await self._repo.update_document(doc, chunk_count=new_count)

        logger.info(f"Chunk {created.id} added to document {doc_id}")
        return ChunkResponse.from_orm(created)

    async def update_chunk(
        self, chunk_id: uuid.UUID, data: UpdateChunkRequest
    ) -> ChunkResponse:
        chunk = await self._repo.get_chunk(chunk_id)
        if not chunk:
            raise NotFoundError(f"Chunk {chunk_id} not found.")
        updates = data.model_dump(exclude_none=True)
        # Map metadata back to JSON if provided
        if "metadata" in updates:
            updates["metadata_json"] = json.dumps(updates.pop("metadata"))
        updated = await self._repo.update_chunk(chunk, **updates)
        return ChunkResponse.from_orm(updated)

    async def delete_chunk(self, chunk_id: uuid.UUID) -> None:
        chunk = await self._repo.get_chunk(chunk_id)
        if not chunk:
            raise NotFoundError(f"Chunk {chunk_id} not found.")
        doc_id = chunk.document_id
        await self._repo.delete_chunk(chunk)
        # Sync document chunk count
        if doc_id:
            doc = await self._repo.get_document(doc_id)
            if doc:
                new_count = await self._repo.count_chunks_for_document(doc_id)
                await self._repo.update_document(doc, chunk_count=new_count)
        logger.info(f"Chunk {chunk_id} deleted")

    # -------------------------------------------------------
    # RAG-ready search interface
    # -------------------------------------------------------

    async def search(self, data: SemanticSearchRequest) -> SemanticSearchResponse:
        """
        Keyword-based search now.
        When pgvector + embedding model are available (Phase 10+),
        swap the repository call to use vector similarity instead.
        The response schema (relevance_score, search_mode) is already
        designed for the vector era.
        """
        chunks = await self._repo.keyword_search(
            query=data.query,
            top_k=data.top_k,
            source_type=data.source_type,
            active_only=data.active_only,
        )

        results = [
            SearchResultItem(
                chunk_id=str(c.id),
                source_name=c.source_name,
                source_type=c.source_type,
                content_text=c.content_text,
                relevance_score=self._keyword_score(data.query, c.content_text),
                page_number=c.page_number,
            )
            for c in chunks
        ]
        # Sort by relevance descending
        results.sort(key=lambda r: r.relevance_score, reverse=True)

        return SemanticSearchResponse(
            query=data.query,
            results=results,
            total_found=len(results),
            search_mode="keyword",
        )

    @staticmethod
    def _keyword_score(query: str, text: str) -> float:
        """
        Lightweight TF-style relevance score.
        Count query word occurrences in text, normalise to [0, 1].
        """
        query_words = query.lower().split()
        text_lower = text.lower()
        if not query_words:
            return 0.0
        hits = sum(text_lower.count(w) for w in query_words)
        # Normalise: 10+ hits = 1.0
        return min(hits / 10.0, 1.0)
