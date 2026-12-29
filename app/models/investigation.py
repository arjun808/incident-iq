from datetime import datetime
from uuid import UUID, uuid4
from sqlalchemy import String, ForeignKey, Boolean, Integer, DateTime, func , Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class Investigation(Base):
    __tablename__ = "investigations"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )

    incident_id: Mapped[UUID] = mapped_column(
        ForeignKey("incidents.id"), unique=True
    )

    review_comment: Mapped[str | None] = mapped_column(
    Text, nullable=True
)

    reviewed_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True), nullable=True
)

    result: Mapped[dict] = mapped_column(JSONB)
    evidence_valid: Mapped[bool] = mapped_column(Boolean)
    validation_errors: Mapped[list[str]] = mapped_column(JSONB)
    attempts: Mapped[int] = mapped_column(Integer)
    review_status: Mapped[str] = mapped_column(String(30))
    review_reason: Mapped[str] = mapped_column(String(255))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )