from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter
)
from app.rag.loader import load_runbooks

header_splitter = MarkdownHeaderTextSplitter(
    headers_to_split_on=[("#", "title"), ("##", "section")],
    strip_headers=False
)

recursive_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=150,
    length_function=len
)


def chunk_runbook(document):
    sections = header_splitter.split_text(document["content"])
    chunks = recursive_splitter.split_documents(sections)

    return [
        {
            "content": chunk.page_content,
            "metadata": {
                **document["metadata"],
                **chunk.metadata,
                "source": document["source"]
            }
        }
        for chunk in chunks
    ]


if __name__ == "__main__":
    for document in load_runbooks():
        chunks = chunk_runbook(document)
        print("Total chunks:", len(chunks))
        for chunk in chunks:
            print(chunk["metadata"])
            print(chunk["content"])
            print("Length:", len(chunk["content"]))
            print("---")