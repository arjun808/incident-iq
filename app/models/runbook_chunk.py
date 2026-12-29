from sqlalchemy import String, Text, Computed, Index
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector
from app.db.base import Base


class RunbookChunk(Base):
    __tablename__ = "runbook_chunks"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    runbook_id: Mapped[str] = mapped_column(String(64), index=True)
    content: Mapped[str] = mapped_column(Text)
    chunk_metadata: Mapped[dict] = mapped_column(JSONB)
    embedding: Mapped[list[float]] = mapped_column(Vector(768))
    embedding_model: Mapped[str] = mapped_column(String(100))

    search_vector: Mapped[str] = mapped_column(
        TSVECTOR,
        Computed(
            "to_tsvector('english'::regconfig, "
            "coalesce(chunk_metadata->>'title', '') "
            "|| ' ' || content)",
            persisted=True
        )
    )

    __table_args__ = (
        Index(
            "ix_runbook_chunks_search_vector",
            "search_vector",
            postgresql_using="gin"
        ),
        Index(
            "ix_runbook_chunks_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"}
        ),
    )