from collections import defaultdict
from app.rag.retriever import retrieve_chunks
from app.rag.keyword_retriever import keyword_search


def hybrid_retrieve(query: str, top_k: int = 3):
    semantic_results = retrieve_chunks(query, top_k=10)
    keyword_results = keyword_search(query, top_k=10)

    scores = defaultdict(float)
    chunks = {}
    rrf_k = 60

    for results in (semantic_results, keyword_results):
        for rank, chunk in enumerate(results, start=1):
            chunk_id = chunk["chunk_id"]
            chunks[chunk_id] = chunk
            scores[chunk_id] += 1 / (rrf_k + rank)

    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )[:top_k]

    return [
        {**chunks[chunk_id], "rrf_score": scores[chunk_id]}
        for chunk_id in ranked_ids
    ]


if __name__ == "__main__":
    results = hybrid_retrieve("Redis connection failure")
    for result in results:
        print(result)