from datetime import datetime
from uuid import UUID, uuid4
from typing import Any

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Text,
    Integer,
    DateTime,
    UniqueConstraint,
    func,
)

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from pgvector.sqlalchemy import Vector
from typing import TYPE_CHECKING
from app.core.database import Base

if TYPE_CHECKING:
    from app.models.document import Document
class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            "chunk_index",
            name="uq_document_chunk_index",
        ),
        CheckConstraint(
        "chunk_index >= 0",
        name="ck_document_chunk_index_nonnegative",
    ),
        CheckConstraint(
        "page_number >= 1",
        name="ck_document_chunk_page_positive",
    ),
    )

    
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    document_id: Mapped[UUID] = mapped_column(ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    page_number: Mapped[int|None] = mapped_column(Integer, nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]|None] = mapped_column(Vector(1536),nullable=True)
    chunk_metadata: Mapped[dict[str,Any]] = mapped_column(JSONB, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    document: Mapped["Document"] = relationship(
    back_populates="chunks",
    lazy="raise",
)