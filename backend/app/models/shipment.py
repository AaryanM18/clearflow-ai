
import uuid
from datetime import datetime, date
from decimal import Decimal
from enum import Enum

from sqlalchemy import (
    String, Text, DateTime, Date, Boolean,
    ForeignKey, ForeignKeyConstraint, UniqueConstraint,
    Integer, Numeric, Enum as SAEnum, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class ShipmentStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    AWAITING_AIRPORT_VERIFICATION = "AWAITING_AIRPORT_VERIFICATION"
    READY_FOR_BILLING = "READY_FOR_BILLING"
    FINAL_INVOICE_READY = "FINAL_INVOICE_READY"
    COMPLETED = "COMPLETED"


class Shipment(Base):
    __tablename__ = "shipments"

    __table_args__ = (
        UniqueConstraint(
            "organization_id", "job_number",
            name="uq_organization_job_number"
        ),
                UniqueConstraint(
            "organization_id", "id",
            name="uq_shipment_organization_id"
        ),
        ForeignKeyConstraint(
            ["organization_id", "client_id"],
            ["clients.organization_id", "clients.id"],
            name="fk_shipment_organization_client"
        ),
        ForeignKeyConstraint(
            ["client_id", "client_bank_details_id"],
            ["client_bank_details.client_id", "client_bank_details.id"],
            name="fk_shipment_client_bank"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("organizations.id"),
        nullable=False,
        index=True
    )

    client_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), index=True
    )

    client_bank_details_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    ad_code_snapshot: Mapped[str | None] = mapped_column(
        String(20)
    )

    job_number: Mapped[str | None] = mapped_column(String(100))
    job_date: Mapped[date | None] = mapped_column(Date)

    status: Mapped[ShipmentStatus] = mapped_column(
        SAEnum(ShipmentStatus, name="shipment_status"),
        default=ShipmentStatus.DRAFT,
        nullable=False,
        index=True
    )

    # Shipment and customs details
    customs_location: Mapped[str | None] = mapped_column(String(100))
    shipping_bill_number: Mapped[str | None] = mapped_column(String(100))
    shipping_bill_date: Mapped[date | None] = mapped_column(Date)
    airway_bill_number: Mapped[str | None] = mapped_column(String(100))

    # Consignee details
    consignee_name: Mapped[str | None] = mapped_column(String(255))
    consignee_address: Mapped[str | None] = mapped_column(Text)
    consignee_country: Mapped[str | None] = mapped_column(String(100))

    # Cargo details
    nature_of_cargo: Mapped[str | None] = mapped_column(String(100))
    number_of_packages: Mapped[int | None] = mapped_column(Integer)
    package_unit: Mapped[str | None] = mapped_column(String(30))
    gross_weight: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    net_weight: Mapped[Decimal | None] = mapped_column(Numeric(14, 3))
    weight_unit: Mapped[str | None] = mapped_column(String(20))
    marks_and_numbers: Mapped[str | None] = mapped_column(Text)

    # Destination details
    port_of_loading: Mapped[str | None] = mapped_column(String(100))
    port_of_discharge: Mapped[str | None] = mapped_column(String(100))
    country_of_discharge: Mapped[str | None] = mapped_column(String(100))
    final_destination_port: Mapped[str | None] = mapped_column(String(100))
    final_destination_country: Mapped[str | None] = mapped_column(String(100))
    state_of_origin: Mapped[str | None] = mapped_column(String(100))

    # Customs and airport verification
    is_nfei: Mapped[bool | None] = mapped_column(Boolean)

    customs_duty: Mapped[Decimal | None] = mapped_column(
        Numeric(18, 2)
    )

    airport_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    airport_verification_notes: Mapped[str | None] = mapped_column(Text)
    remarks: Mapped[str | None] = mapped_column(Text)

    completed_at: Mapped[datetime | None] = mapped_column(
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
