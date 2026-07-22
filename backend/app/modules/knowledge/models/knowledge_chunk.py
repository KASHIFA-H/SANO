"""
KnowledgeChunk Model
Represents one unit of ingested knowledge from the knowledge base.
A source document is split into multiple semantically meaningful chunks.

source_type: pdf | faq | sql
status: active | inactive (soft-delete, inactive chunks are skipped by RAG)
"""

import uuid

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase


class KnowledgeChunk(SANOBase):
    __tablename__ = "knowledge_chunks"

    # --- Source info ---
    source_name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # pdf | faq | sql

    # --- Content ---
    content_text: Mapped[str] = mapped_column(Text, nullable=False)
    embedding_ref: Mapped[str | None] = mapped_column(
        String(300), nullable=True
    )  # reference ID in the vector DB

    # --- Document structure ---
    document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )  # Groups chunks from the same source document
    page_number: Mapped[int | None] = mapped_column(Integer, nullable=True)
    chunk_index: Mapped[int | None] = mapped_column(Integer, nullable=True)
    metadata_json: Mapped[str | None] = mapped_column(
        Text, nullable=True
    )  # JSON string for extra metadata

    # --- Ingestion ---
    ingested_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, index=True
    )

    # --- Relationships ---
    resolutions: Mapped[list["Resolution"]] = relationship(  # type: ignore[name-defined]
        "Resolution",
        secondary="resolution_chunks",
        back_populates="knowledge_chunks",
        lazy="noload",
    )
    ingested_by: Mapped["User | None"] = relationship(  # type: ignore[name-defined]
        "User", lazy="noload"
    )
