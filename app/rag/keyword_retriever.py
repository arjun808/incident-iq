import re
from sqlalchemy import select, func, literal_column
from app.db.session import SessionLocal
from app.models.runbook_chunk import RunbookChunk


def keyword_search(query: str, top_k: int = 5):
    language = literal_column("'english'::regconfig")
    search_vector = RunbookChunk.search_vector

    def build_statement(text):
        search_query = func.websearch_to_tsquery(language, text)
        rank = func.ts_rank_cd(search_vector, search_query)

        return (
            select(RunbookChunk, rank.label("rank"))
            .where(search_vector.op("@@")(search_query))
            .order_by(rank.desc(), RunbookChunk.id)
            .limit(top_k)
        )

    with SessionLocal() as db:
        rows = db.execute(build_statement(query)).all()

        if not rows:
            words = re.findall(r"\w+", query)
            fallback_query = " OR ".join(
                f'"{word}"' for word in words
            )

            if fallback_query:
                rows = db.execute(
                    build_statement(fallback_query)
                ).all()

        return [
            {
                "chunk_id": chunk.id,
                "content": chunk.content,
                "metadata": chunk.chunk_metadata,
                "keyword_score": float(score)
            }
            for chunk, score in rows
        ]