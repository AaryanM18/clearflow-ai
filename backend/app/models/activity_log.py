
import uuid
from datetime import datetime

from sqlalchemy import (
    String, Text, DateTime,
    ForeignKey, ForeignKeyConstraint,
    Index, func
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "shipment_id"],
            ["shipments.organization_id", "shipments.id"],
            name="fk_activity_organization_shipment"
        ),
        Index(
            "ix_activity_organization_created",
            "organization_id", "created_at"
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

    shipment_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        index=True
    )

    # Actor information
    actor_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        index=True
    )

    actor_type: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    # Activity information
    action: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )

    entity_type: Mapped[str | None] = mapped_column(
        String(100)
    )

    entity_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True)
    )

    description: Mapped[str | None] = mapped_column(Text)

    # Change tracking
    old_values: Mapped[dict | None] = mapped_column(JSONB)

    new_values: Mapped[dict | None] = mapped_column(JSONB)

    event_metadata: Mapped[dict | None] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
