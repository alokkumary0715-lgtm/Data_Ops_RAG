
import time

from app.ingestion.loaders import load_documents
from app.ingestion.chunking import chunk_documents
from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import get_collection, store_chunks


DATA_PATH = "data/raw"


def main():
    start_time = time.perf_counter()

    # 1. Load and chunk current documents
    documents = load_documents(DATA_PATH)
    chunks = chunk_documents(documents)

    collection = get_collection()

    # 2. Read existing document hashes from ChromaDB
    existing = collection.get(
        include=["metadatas"]
    )

    existing_hashes = {}

    for metadata in existing["metadatas"]:
        existing_hashes[metadata["source"]] = metadata["content_hash"]

    # 3. Calculate current hashes
    current_hashes = {}

    for chunk in chunks:
        current_hashes[chunk["metadata"]["source"]] = (
            chunk["metadata"]["content_hash"]
        )

    # 4. Identify changed and new documents
    changed_sources = {
        source
        for source, content_hash in current_hashes.items()
        if existing_hashes.get(source) != content_hash
    }

    # 5. Identify deleted documents
    deleted_sources = set(existing_hashes) - set(current_hashes)

    # 6. Remove deleted documents from vector DB
    for source in deleted_sources:
        collection.delete(where={"source": source})
        print("Deleted:", source)

    # 7. Select only chunks from changed documents
    changed_chunks = [
        chunk for chunk in chunks
        if chunk["metadata"]["source"] in changed_sources
    ]

    # 8. Generate embeddings only for changed chunks
    if changed_chunks:
        texts = [chunk["content"] for chunk in changed_chunks]

        embedding_start = time.perf_counter()
        embeddings = generate_embeddings(texts)
        embedding_time = time.perf_counter() - embedding_start

        store_chunks(changed_chunks, embeddings)
    else:
        embedding_time = 0
        print("No new or modified documents. Skipping embeddings.")

    total_time = time.perf_counter() - start_time

    # 9. Report metrics
    print("\n========== INCREMENTAL INDEXING METRICS ==========")
    print("Documents loaded:", len(documents))
    print("New/modified documents:", len(changed_sources))
    print("Deleted documents:", len(deleted_sources))
    print("Chunks needing indexing:", len(changed_chunks))
    print("Embedding time:", round(embedding_time, 2), "seconds")
    print("Total time:", round(total_time, 2), "seconds")
    print("Total chunks in database:", collection.count())


if __name__ == "__main__":
    main()
