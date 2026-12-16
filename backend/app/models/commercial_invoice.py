
import uuid
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import (
    String, Text, Date, DateTime,
    Numeric, ForeignKey, ForeignKeyConstraint,
    UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class CommercialInvoice(Base):
    __tablename__ = "commercial_invoices"

    __table_args__ = (
        UniqueConstraint(
            "shipment_id", "id",
            name="uq_commercial_invoice_shipment_id"
        ),
        ForeignKeyConstraint(
            ["shipment_id", "document_id"],
            ["documents.shipment_id", "documents.id"],
            name="fk_commercial_invoice_document"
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

    document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    # Invoice details
    invoice_number: Mapped[str | None] = mapped_column(String(100))
    invoice_date: Mapped[date | None] = mapped_column(Date)
    invoice_terms: Mapped[str | None] = mapped_column(String(30))
    payment_terms: Mapped[str | None] = mapped_column(Text)

    # Buyer details
    buyer_name: Mapped[str | None] = mapped_column(String(255))
    buyer_address: Mapped[str | None] = mapped_column(Text)
    buyer_country: Mapped[str | None] = mapped_column(String(100))

    # Currency details
    currency: Mapped[str | None] = mapped_column(String(3))
    exchange_rate: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 6)
    )

    # Commercial invoice amounts
    total_product_value: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2)
    )

    freight: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    insurance: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    commission: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    discount: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    packing_charges: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    other_charges: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))

    total_invoice_value: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2)
    )

    fob_value: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))
    fob_value_inr: Mapped[Decimal | None] = mapped_column(Numeric(18, 2))

    remarks: Mapped[str | None] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
