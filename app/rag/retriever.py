from sqlalchemy import select
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.runbook_chunk import RunbookChunk
from app.rag.embeddings import get_embeddings


def retrieve_chunks(query: str, top_k: int = 3):
    settings = get_settings()

    query_vector = get_embeddings().embed_query(
        query,
        task_type="RETRIEVAL_QUERY"
    )

    distance = RunbookChunk.embedding.cosine_distance(
        query_vector
    )

    stmt = (
        select(RunbookChunk, distance.label("distance"))
        .where(RunbookChunk.embedding_model == settings.embedding_model)
        .order_by(distance)
        .limit(top_k)
    )

    with SessionLocal() as db:
        rows = db.execute(stmt).all()

        return [
            {   "chunk_id": chunk.id,
                "content": chunk.content,
                "metadata": chunk.chunk_metadata,
                "score": float(1 - dist)
            }
            for chunk, dist in rows
        ]


if __name__ == "__main__":
    results = retrieve_chunks(
        "Timeout acquiring PostgreSQL connection"
    )

    for result in results:
        print(result)