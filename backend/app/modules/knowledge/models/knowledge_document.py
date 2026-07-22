"""
KnowledgeDocument Model
Represents a source document uploaded to the knowledge base.
One document produces many KnowledgeChunks.

status: pending | processing | indexed | failed
source_type: pdf | faq | sql | text | url
"""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import SANOBase

VALID_SOURCE_TYPES = frozenset({"pdf", "faq", "sql", "text", "url"})
VALID_DOC_STATUSES = frozenset({"pending", "processing", "indexed", "failed"})


class KnowledgeDocument(SANOBase):
    __tablename__ = "knowledge_documents"

    # --- Identity ---
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_type: Mapped[str] = mapped_column(
        String(50), nullable=False, index=True
    )  # pdf | faq | sql | text | url
    source_url: Mapped[str | None] = mapped_column(
        String(500), nullable=True
    )  # URL or file path

    # --- Processing state ---
    status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="pending", index=True
    )  # pending | processing | indexed | failed
    chunk_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    # --- Ownership ---
    uploaded_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # --- Timestamps ---
    indexed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # --- Relationships ---
    uploaded_by: Mapped["User | None"] = relationship(  # type: ignore[name-defined]
        "User", lazy="noload"
    )
    chunks: Mapped[list["KnowledgeChunk"]] = relationship(  # type: ignore[name-defined]
        "KnowledgeChunk",
        primaryjoin="KnowledgeDocument.id == foreign(KnowledgeChunk.document_id)",
        lazy="noload",
        viewonly=True,
    )
