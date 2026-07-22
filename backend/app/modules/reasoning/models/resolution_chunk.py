"""
Resolution–KnowledgeChunk association table (many-to-many).
A resolution can reference multiple knowledge chunks,
and a chunk can appear in multiple resolutions.
"""

import uuid

from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.dialects.postgresql import UUID

from app.db.base import SANOBase

resolution_chunks = Table(
    "resolution_chunks",
    SANOBase.metadata,
    Column(
        "resolution_id",
        UUID(as_uuid=True),
        ForeignKey("resolutions.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
    Column(
        "chunk_id",
        UUID(as_uuid=True),
        ForeignKey("knowledge_chunks.id", ondelete="CASCADE"),
        primary_key=True,
        nullable=False,
    ),
)
