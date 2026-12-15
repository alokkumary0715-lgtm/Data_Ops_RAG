import re

from rank_bm25 import BM25Okapi

from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import get_collection


def tokenize(text: str) -> list[str]:
    return re.findall(r"\b\w+\b", text.lower())


def search_hybrid(
    query: str,
    top_k: int = 3,
    source_filter: str | None = None
) -> list[dict]:

    if not query.strip():
        raise ValueError("Query cannot be empty")

    collection = get_collection()

    where = {"source": source_filter} if source_filter else None

    stored = collection.get(
        where=where,
        include=["documents", "metadatas"]
    )

    documents = stored["documents"]
    metadatas = stored["metadatas"]
    ids = stored["ids"]

    if not documents:
        return []

    # A. BM25 keyword search
    tokenized_docs = [tokenize(doc) for doc in documents]
    bm25 = BM25Okapi(tokenized_docs)

    query_tokens = tokenize(query)
    bm25_scores = bm25.get_scores(query_tokens)

    bm25_ranking = sorted(
        range(len(documents)),
        key=lambda i: bm25_scores[i],
        reverse=True
    )

    # B. Vector semantic search
    query_embedding = generate_embeddings([query])[0]

    vector_results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(len(documents), max(top_k * 3, top_k)),
        where=where,
        include=["documents", "metadatas", "distances"]
    )

    vector_ranking = [
        result_id
        for result_id in vector_results["ids"][0]
    ]

    # C. Reciprocal Rank Fusion
    rrf_scores = {}
    rank_constant = 60

    for ranking in (bm25_ranking, vector_ranking):
        for rank, index_or_id in enumerate(ranking, start=1):

            if isinstance(index_or_id, int):
                doc_id = ids[index_or_id]
            else:
                doc_id = index_or_id

            rrf_scores[doc_id] = (
                rrf_scores.get(doc_id, 0)
                + 1 / (rank_constant + rank)
            )

    # Diagnostic lookups
    bm25_score_lookup = {
        ids[index]: float(bm25_scores[index])
        for index in range(len(ids))
    }

    vector_distance_lookup = {
        result_id: float(distance)
        for result_id, distance in zip(
            vector_results["ids"][0],
            vector_results["distances"][0]
        )
    }

    # D. Sort combined results
    ranked_ids = sorted(
        rrf_scores,
        key=rrf_scores.get,
        reverse=True
    )

    document_lookup = {
        doc_id: (doc, metadata)
        for doc_id, doc, metadata
        in zip(ids, documents, metadatas)
    }

    final_results = []

    for doc_id in ranked_ids[:top_k]:
        doc, metadata = document_lookup[doc_id]

        final_results.append({
            "content": doc,
            "metadata": metadata,
            "rrf_score": rrf_scores[doc_id],
            "bm25_score": bm25_score_lookup.get(doc_id, 0.0),
            "vector_distance": vector_distance_lookup.get(doc_id)
        })

    return final_results