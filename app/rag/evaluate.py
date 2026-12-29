from sqlalchemy import select
from app.db.session import SessionLocal
from app.models.runbook_chunk import RunbookChunk
from app.rag.retriever import retrieve_chunks
from app.rag.hybrid_retriever import hybrid_retrieve

TEST_CASES = [
    ("Why are database connections exhausted?", [
        ("RB-001", "Possible causes"),
        ("RB-001", "Investigation")
    ]),
    ("How do I fix a Redis connection failure?", [
        ("RB-002", "Remediation"),
        ("RB-002", "Investigation")
    ]),
    ("How do I investigate Kafka consumer lag?", [
        ("RB-003", "Investigation"),
        ("RB-003", "Possible causes")
    ]),
    ("What causes HTTP 504 errors?", [
        ("RB-004", "Possible causes"),
        ("RB-004", "Symptoms")
    ]),
    ("How do I recover from a failed deployment?", [
        ("RB-005", "Remediation"),
        ("RB-005", "Investigation")
    ])
]


def evaluate(retriever, k=3):
    with SessionLocal() as db:
        chunks = db.execute(select(RunbookChunk)).scalars().all()
        chunk_map = {
            (c.runbook_id, c.chunk_metadata["section"]): c.id
            for c in chunks
        }

    precisions, recalls = [], []

    for query, sections in TEST_CASES:
        relevant_ids = {chunk_map[s] for s in sections}

        results = retriever(query, top_k=k)
        retrieved_ids = {r["chunk_id"] for r in results}

        true_positives = len(relevant_ids & retrieved_ids)
        precision = true_positives / k
        recall = true_positives / len(relevant_ids)

        precisions.append(precision)
        recalls.append(recall)

        print(f"Query: {query}")
        print(f"Precision@{k}: {precision:.2f}")
        print(f"Recall@{k}: {recall:.2f}")
        print("----------------")

    return {
        "mean_precision": sum(precisions) / len(precisions),
        "mean_recall": sum(recalls) / len(recalls)
    }


if __name__ == "__main__":
    print("SEMANTIC SEARCH")
    semantic_metrics = evaluate(retrieve_chunks)

    print("\nHYBRID SEARCH")
    hybrid_metrics = evaluate(hybrid_retrieve)

    print("\nFINAL COMPARISON")
    print("Semantic:", semantic_metrics)
    print("Hybrid:", hybrid_metrics)