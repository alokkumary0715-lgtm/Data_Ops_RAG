
from app.ingestion.loaders import load_documents
from app.ingestion.chunking import chunk_documents
from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import store_chunks

import time


def main():

    start_time = time.perf_counter()

    # Step 1: Load documents
    documents = load_documents("data/raw")

    print("Documents loaded:", len(documents))

    # Step 2: Create chunks
    chunks = chunk_documents(documents)

    print("Total chunks:", len(chunks))

    if not chunks:
        print("No chunks found. Nothing to index.")
        return

    # Step 3: Extract text
    texts = [
        chunk["content"]
        for chunk in chunks
    ]

    # Step 4: Generate embeddings
    embedding_start = time.perf_counter()

    embeddings = generate_embeddings(texts)

    embedding_time = time.perf_counter() - embedding_start

    # Step 5: Store in ChromaDB
    store_chunks(chunks, embeddings)

    total_time = time.perf_counter() - start_time

    # Step 6: Report metrics
    print("\n========== INDEXING METRICS ==========")

    print("Documents:", len(documents))
    print("Chunks:", len(chunks))
    print("Embedding dimensions:", len(embeddings[0]))
    print("Embedding time:", round(embedding_time, 2), "seconds")
    print("Total indexing time:", round(total_time, 2), "seconds")


if __name__ == "__main__":
    main()
