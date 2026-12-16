
import uuid
from datetime import datetime

from sqlalchemy import (
    String, Boolean, DateTime,
    ForeignKey, UniqueConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.core.database import Base


class ClientBankDetails(Base):
    __tablename__ = "client_bank_details"

    __table_args__ = (
        UniqueConstraint(
            "client_id", "ad_code",
            name="uq_client_ad_code"
        ),
        UniqueConstraint(
            "client_id", "id",
            name="uq_client_bank_id"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    client_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("clients.id"),
        nullable=False,
        index=True
    )

    ad_code: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    bank_name: Mapped[str | None] = mapped_column(String(255))
    branch_name: Mapped[str | None] = mapped_column(String(255))
    ifsc_code: Mapped[str | None] = mapped_column(String(11))
    account_reference: Mapped[str | None] = mapped_column(String(100))

    is_verified: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False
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
