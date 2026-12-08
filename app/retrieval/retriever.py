
from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import get_collection


def search_documents(query: str, top_k: int = 3) -> list[dict]:
    if not query.strip():
        raise ValueError("Query cannot be empty")

    collection = get_collection()
    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    # 1. Convert user query into an embedding
    query_embedding = generate_embeddings([query])[0]

    # 2. Search similar vectors in ChromaDB
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total_chunks),
        include=["documents", "metadatas", "distances"]
    )

    # 3. Format search results
    retrieved_documents = []

    for document, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        retrieved_documents.append({
            "content": document,
            "metadata": metadata,
            "distance": distance,
            "similarity": 1 - distance
        })

    return retrieved_documents
