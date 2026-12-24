import sys

from pathlib import Path
from functools import lru_cache
from mcp.server.fastmcp import FastMCP

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(PROJECT_ROOT))

from rag.retrieval.search import MarketingRetriever

mcp = FastMCP("marketing-knowledge-mcp")


@lru_cache(maxsize=1)
def get_retriever():
    return MarketingRetriever()


@mcp.tool()
def search_knowledge(
    query: str,
    top_k: int = 5,
    mode: str = "rerank"
) -> dict:
    """Поиск по профессиональной базе знаний маркетинга и телекома."""

    if not query.strip():
        raise ValueError("Empty query")

    if len(query) > 2000:
        raise ValueError("Query too long")

    top_k = max(1, min(top_k, 10))

    return get_retriever().search(
        query=query,
        top_k=top_k,
        mode=mode
    )


@mcp.tool()
def list_documents() -> list[dict]:
    """Список документов профессиональной базы знаний."""

    documents = {}

    for item in get_retriever().corpus.values():

        doc_id = item["document_id"]

        if doc_id not in documents:

            documents[doc_id] = {
                "document_id": doc_id,
                "filename": item["filename"],
                "category": item.get("category"),
                "document_type": item.get("document_type"),
                "published_at": item.get("published_at"),
                "source_url": item.get("source_url"),
                "chunks": 0
            }

        documents[doc_id]["chunks"] += 1

    return list(documents.values())


@mcp.tool()
def get_document_metadata(document_id: str) -> dict:
    """Метаданные документа по его идентификатору."""

    for document in list_documents():

        if document["document_id"] == document_id:
            return document

    return {"error": "Document not found"}


@mcp.tool()
def get_document_chunks(
    document_id: str,
    limit: int = 10,
    offset: int = 0
) -> list[dict]:
    """Получить фрагменты выбранного документа."""

    limit = max(1, min(limit, 20))
    offset = max(0, offset)

    chunks = [
        item
        for item in get_retriever().corpus.values()
        if item["document_id"] == document_id
    ]

    chunks.sort(
        key=lambda item: item["chunk_index"]
    )

    return chunks[offset:offset + limit]


@mcp.tool()
def get_chunk(chunk_id: str) -> dict:
    """Получить текст и метаданные конкретного фрагмента."""

    return get_retriever().corpus.get(
        chunk_id,
        {"error": "Chunk not found"}
    )


@mcp.tool()
def knowledge_statistics() -> dict:
    """Статистика профессиональной базы знаний."""

    retriever = get_retriever()

    return {
        "collection": retriever.collection,
        "documents": len(list_documents()),
        "chunks": len(retriever.corpus),
        "embedding_model": "bge-m3",
        "vector_dimensions": 1024,
        "search_modes": [
            "dense",
            "hybrid",
            "rerank"
        ],
        "access": "read_only"
    }


from economics_tools import register as register_economics
register_economics(mcp)


if __name__ == "__main__":
    mcp.run(transport="stdio")
