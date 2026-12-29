from functools import lru_cache
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from app.core.config import get_settings
from app.rag.loader import load_runbooks
from app.rag.chunker import chunk_runbook


@lru_cache(maxsize=1)
def get_embeddings():
    settings = get_settings()

    return GoogleGenerativeAIEmbeddings(
        google_api_key=settings.google_api_key.get_secret_value(),
        model=settings.embedding_model,
        output_dimensionality=settings.embedding_dimension
    )


def embed_chunks(chunks):
    texts = [chunk["content"] for chunk in chunks]
    titles = [chunk["metadata"]["title"] for chunk in chunks]

    return get_embeddings().embed_documents(
        texts,
        titles=titles,
        task_type="RETRIEVAL_DOCUMENT"
    )

if __name__ == "__main__":
    chunks = []

    for document in load_runbooks():
        chunks.extend(chunk_runbook(document))

    vectors = embed_chunks(chunks)

    print("Total embeddings:", len(vectors))
    print("Vector dimension:", len(vectors[0]))