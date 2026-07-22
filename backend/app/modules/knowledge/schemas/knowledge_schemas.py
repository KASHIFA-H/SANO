"""
Knowledge Base Schemas — Pydantic v2
Request / response models for documents and chunks.
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

from app.modules.knowledge.models.knowledge_document import (
    VALID_DOC_STATUSES,
    VALID_SOURCE_TYPES,
)


# -------------------------------------------------------
# Document schemas
# -------------------------------------------------------

class CreateDocumentRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    description: Optional[str] = Field(None, max_length=2000)
    source_type: str = Field(..., description=f"One of: {sorted(VALID_SOURCE_TYPES)}")
    source_url: Optional[str] = Field(None, max_length=500)

    @field_validator("source_type")
    @classmethod
    def validate_source_type(cls, v: str) -> str:
        if v not in VALID_SOURCE_TYPES:
            raise ValueError(f"source_type must be one of: {sorted(VALID_SOURCE_TYPES)}")
        return v


class UpdateDocumentRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=300)
    description: Optional[str] = Field(None, max_length=2000)
    status: Optional[str] = None
    source_url: Optional[str] = Field(None, max_length=500)

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and v not in VALID_DOC_STATUSES:
            raise ValueError(f"status must be one of: {sorted(VALID_DOC_STATUSES)}")
        return v


class DocumentResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    source_type: str
    source_url: Optional[str]
    status: str
    chunk_count: int
    error_message: Optional[str]
    uploaded_by_id: Optional[str]
    indexed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, d) -> "DocumentResponse":
        return cls(
            id=str(d.id),
            title=d.title,
            description=d.description,
            source_type=d.source_type,
            source_url=d.source_url,
            status=d.status,
            chunk_count=d.chunk_count,
            error_message=d.error_message,
            uploaded_by_id=str(d.uploaded_by_id) if d.uploaded_by_id else None,
            indexed_at=d.indexed_at,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# -------------------------------------------------------
# Chunk schemas
# -------------------------------------------------------

class CreateChunkRequest(BaseModel):
    """Manually add a knowledge chunk to a document."""
    content_text: str = Field(..., min_length=1, max_length=50000)
    page_number: Optional[int] = Field(None, ge=1)
    chunk_index: Optional[int] = Field(None, ge=0)
    metadata: Optional[dict[str, Any]] = None


class UpdateChunkRequest(BaseModel):
    content_text: Optional[str] = Field(None, min_length=1, max_length=50000)
    is_active: Optional[bool] = None
    embedding_ref: Optional[str] = Field(None, max_length=300)


class ChunkResponse(BaseModel):
    id: str
    document_id: Optional[str]
    source_name: str
    source_type: str
    content_text: str
    embedding_ref: Optional[str]
    page_number: Optional[int]
    chunk_index: Optional[int]
    is_active: bool
    metadata: Optional[dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_orm(cls, c) -> "ChunkResponse":
        import json
        meta = None
        if c.metadata_json:
            try:
                meta = json.loads(c.metadata_json)
            except Exception:
                meta = None
        return cls(
            id=str(c.id),
            document_id=str(c.document_id) if c.document_id else None,
            source_name=c.source_name,
            source_type=c.source_type,
            content_text=c.content_text,
            embedding_ref=c.embedding_ref,
            page_number=c.page_number,
            chunk_index=c.chunk_index,
            is_active=c.is_active,
            metadata=meta,
            created_at=c.created_at,
            updated_at=c.updated_at,
        )


class ChunkListResponse(BaseModel):
    items: list[ChunkResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


# -------------------------------------------------------
# RAG-ready search interface (no LLM yet)
# -------------------------------------------------------

class SemanticSearchRequest(BaseModel):
    """
    Placeholder for future vector similarity search.
    Accepts a query string; returns matching chunks ranked by relevance.
    LLM / embedding model integration is Phase 10+.
    """
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(5, ge=1, le=20)
    source_type: Optional[str] = None
    active_only: bool = True


class SearchResultItem(BaseModel):
    chunk_id: str
    source_name: str
    source_type: str
    content_text: str
    relevance_score: float  # 0.0–1.0; 1.0 = exact keyword match (pre-embedding)
    page_number: Optional[int]


class SemanticSearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
    total_found: int
    search_mode: str  # "keyword" | "vector" — currently always "keyword"
