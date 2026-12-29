from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import String, DateTime, func
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        default=uuid4
    )
    investigation_attempt_id: Mapped[UUID | None] = mapped_column(
    PG_UUID(as_uuid=True),
    nullable=True
)
    title: Mapped[str] = mapped_column(String(255))
    service: Mapped[str] = mapped_column(String(100))
    logs: Mapped[list[dict]] = mapped_column(JSONB)

    status: Mapped[str] = mapped_column(
        String(30),
        default="pending",
        server_default="pending",
        index=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )