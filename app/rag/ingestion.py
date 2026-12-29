import hashlib
from sqlalchemy.dialects.postgresql import insert

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.runbook_chunk import RunbookChunk
from app.rag.loader import load_runbooks
from app.rag.chunker import chunk_runbook
from app.rag.embeddings import embed_chunks


def ingest_runbooks():
    settings = get_settings()
    chunks = []

    for document in load_runbooks():
        chunks.extend(chunk_runbook(document))

    if not chunks:
        print("No chunks found")
        return

    vectors = embed_chunks(chunks)

    if len(chunks) != len(vectors):
        raise ValueError("Embedding count mismatch")

    with SessionLocal.begin() as db:
        for chunk, vector in zip(chunks, vectors):
            metadata = chunk["metadata"]

            if len(vector) != settings.embedding_dimension:
                raise ValueError("Invalid embedding dimension")

            chunk_id = hashlib.sha256(
                (metadata["id"] + chunk["content"]).encode()
            ).hexdigest()

            stmt = insert(RunbookChunk).values(
                id=chunk_id,
                runbook_id=metadata["id"],
                content=chunk["content"],
                chunk_metadata=metadata,
                embedding=vector,
                embedding_model=settings.embedding_model
            )

            stmt = stmt.on_conflict_do_nothing(
                index_elements=["id"]
            )
            db.execute(stmt)

    print(f"Processed {len(chunks)} chunks")


if __name__ == "__main__":
    ingest_runbooks()