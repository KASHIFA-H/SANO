"""
Knowledge Repository
DB queries for documents and chunks. No business logic.
"""

import math
import uuid
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.knowledge.models.knowledge_chunk import KnowledgeChunk
from app.modules.knowledge.models.knowledge_document import KnowledgeDocument


class KnowledgeRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    # -------------------------------------------------------
    # Documents
    # -------------------------------------------------------

    async def get_document(self, doc_id: uuid.UUID) -> Optional[KnowledgeDocument]:
        result = await self._db.execute(
            select(KnowledgeDocument).where(KnowledgeDocument.id == doc_id)
        )
        return result.scalar_one_or_none()

    async def list_documents(
        self,
        source_type: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[KnowledgeDocument], int]:
        q = select(KnowledgeDocument)
        cq = select(func.count()).select_from(KnowledgeDocument)
        if source_type:
            q = q.where(KnowledgeDocument.source_type == source_type)
            cq = cq.where(KnowledgeDocument.source_type == source_type)
        if status:
            q = q.where(KnowledgeDocument.status == status)
            cq = cq.where(KnowledgeDocument.status == status)
        offset = (page - 1) * page_size
        q = q.order_by(KnowledgeDocument.created_at.desc()).offset(offset).limit(page_size)
        total = (await self._db.execute(cq)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total

    async def create_document(self, doc: KnowledgeDocument) -> KnowledgeDocument:
        self._db.add(doc)
        await self._db.flush()
        return doc

    async def update_document(self, doc: KnowledgeDocument, **fields) -> KnowledgeDocument:
        for k, v in fields.items():
            setattr(doc, k, v)
        self._db.add(doc)
        return doc

    async def delete_document(self, doc: KnowledgeDocument) -> None:
        await self._db.delete(doc)

    # -------------------------------------------------------
    # Chunks
    # -------------------------------------------------------

    async def get_chunk(self, chunk_id: uuid.UUID) -> Optional[KnowledgeChunk]:
        result = await self._db.execute(
            select(KnowledgeChunk).where(KnowledgeChunk.id == chunk_id)
        )
        return result.scalar_one_or_none()

    async def list_chunks(
        self,
        document_id: Optional[uuid.UUID] = None,
        source_type: Optional[str] = None,
        active_only: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[KnowledgeChunk], int]:
        q = select(KnowledgeChunk)
        cq = select(func.count()).select_from(KnowledgeChunk)
        if document_id:
            q = q.where(KnowledgeChunk.document_id == document_id)
            cq = cq.where(KnowledgeChunk.document_id == document_id)
        if source_type:
            q = q.where(KnowledgeChunk.source_type == source_type)
            cq = cq.where(KnowledgeChunk.source_type == source_type)
        if active_only:
            q = q.where(KnowledgeChunk.is_active == True)   # noqa: E712
            cq = cq.where(KnowledgeChunk.is_active == True) # noqa: E712
        offset = (page - 1) * page_size
        q = q.order_by(KnowledgeChunk.chunk_index.asc().nulls_last(),
                       KnowledgeChunk.created_at.asc()).offset(offset).limit(page_size)
        total = (await self._db.execute(cq)).scalar_one()
        rows = list((await self._db.execute(q)).scalars().all())
        return rows, total

    async def create_chunk(self, chunk: KnowledgeChunk) -> KnowledgeChunk:
        self._db.add(chunk)
        await self._db.flush()
        return chunk

    async def update_chunk(self, chunk: KnowledgeChunk, **fields) -> KnowledgeChunk:
        for k, v in fields.items():
            setattr(chunk, k, v)
        self._db.add(chunk)
        return chunk

    async def delete_chunk(self, chunk: KnowledgeChunk) -> None:
        await self._db.delete(chunk)

    # -------------------------------------------------------
    # Keyword search (RAG-ready interface)
    # -------------------------------------------------------

    async def keyword_search(
        self,
        query: str,
        top_k: int = 5,
        source_type: Optional[str] = None,
        active_only: bool = True,
    ) -> list[KnowledgeChunk]:
        """
        Simple ILIKE keyword search.
        Returns up to top_k matching chunks ordered by most recent.
        Vector/semantic search will replace this in Phase 10+ when
        an embedding model and pgvector are integrated.
        """
        q = select(KnowledgeChunk).where(
            KnowledgeChunk.content_text.ilike(f"%{query}%")
        )
        if source_type:
            q = q.where(KnowledgeChunk.source_type == source_type)
        if active_only:
            q = q.where(KnowledgeChunk.is_active == True)  # noqa: E712
        q = q.order_by(KnowledgeChunk.created_at.desc()).limit(top_k)
        result = await self._db.execute(q)
        return list(result.scalars().all())

    async def count_chunks_for_document(self, document_id: uuid.UUID) -> int:
        result = await self._db.execute(
            select(func.count()).select_from(KnowledgeChunk).where(
                KnowledgeChunk.document_id == document_id
            )
        )
        return result.scalar_one()
