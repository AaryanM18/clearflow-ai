
import uuid
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    String, Text, DateTime, BigInteger,
    ForeignKey, UniqueConstraint,
    Enum as SAEnum, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class DocumentSource(str, Enum):
    GMAIL = "GMAIL"
    MANUAL_UPLOAD = "MANUAL_UPLOAD"


class DocumentType(str, Enum):
    COMMERCIAL_INVOICE = "COMMERCIAL_INVOICE"
    PACKING_LIST = "PACKING_LIST"
    AIRWAY_BILL = "AIRWAY_BILL"
    SHIPPING_BILL = "SHIPPING_BILL"
    SUPPORTING_DOCUMENT = "SUPPORTING_DOCUMENT"
    UNKNOWN = "UNKNOWN"


class ExtractionStatus(str, Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    EXTRACTED = "EXTRACTED"
    FAILED = "FAILED"


class Document(Base):
    __tablename__ = "documents"

    __table_args__ = (
        UniqueConstraint(
            "shipment_id", "checksum",
            name="uq_shipment_document_checksum"
        ),
        UniqueConstraint(
            "shipment_id", "id",
            name="uq_document_shipment_id"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    shipment_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("shipments.id"),
        nullable=False,
        index=True
    )

    original_filename: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    storage_path: Mapped[str] = mapped_column(
        Text, unique=True, nullable=False
    )

    mime_type: Mapped[str] = mapped_column(
        String(100), default="application/pdf"
    )

    file_size: Mapped[int] = mapped_column(
        BigInteger, nullable=False
    )

    checksum: Mapped[str] = mapped_column(
        String(64), nullable=False
    )

    source: Mapped[DocumentSource] = mapped_column(
        SAEnum(DocumentSource, name="document_source"),
        nullable=False
    )

    document_type: Mapped[DocumentType] = mapped_column(
        SAEnum(DocumentType, name="document_type"),
        default=DocumentType.UNKNOWN,
        nullable=False
    )

    extraction_status: Mapped[ExtractionStatus] = mapped_column(
        SAEnum(ExtractionStatus, name="extraction_status"),
        default=ExtractionStatus.PENDING,
        nullable=False
    )

    gmail_message_id: Mapped[str | None] = mapped_column(
        String(255)
    )

    gmail_attachment_id: Mapped[str | None] = mapped_column(Text)

    extraction_error: Mapped[str | None] = mapped_column(Text)

    extracted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    archived_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
