from uuid import UUID, uuid4
from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column,relationship
from datetime import datetime
from typing import TYPE_CHECKING
from app.core.database import Base
from enum import Enum as PyEnum
from sqlalchemy import Enum as SAEnum
if TYPE_CHECKING:
    from app.models.document_chunk import DocumentChunk
class DocumentStatus(str, PyEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[UUID] = mapped_column(
        primary_key=True,
        default=uuid4,
        
    )

    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        
    )
    content_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
    )
    source_uri: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    status: Mapped[DocumentStatus] = mapped_column(
        SAEnum(DocumentStatus),
        default=DocumentStatus.PENDING,
        server_default=DocumentStatus.PENDING.value,
        nullable=False,
    ) 
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    chunks: Mapped[list["DocumentChunk"]] = relationship(back_populates="document", cascade="all, delete-orphan",passive_deletes=True,
    lazy="raise")