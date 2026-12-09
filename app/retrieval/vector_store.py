
import chromadb

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "dataops_knowledge"


def get_collection():
    client = chromadb.PersistentClient(path=CHROMA_PATH)

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )


def store_chunks(chunks: list[dict], embeddings: list[list[float]]):
    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch")

    if not chunks:
        return

    collection = get_collection()

    # Group chunks by source document
    sources = set(
        chunk["metadata"]["source"]
        for chunk in chunks
    )

    for source in sources:

        source_chunks = [
            chunk for chunk in chunks
            if chunk["metadata"]["source"] == source
        ]

        source_embeddings = [
            embeddings[chunks.index(chunk)]
            for chunk in source_chunks
        ]

        # Remove old chunks belonging to this source
        collection.delete(
            where={"source": source}
        )

        # Insert latest chunks
        collection.add(
            ids=[
                chunk["metadata"]["chunk_id"]
                for chunk in source_chunks
            ],
            documents=[
                chunk["content"]
                for chunk in source_chunks
            ],
            metadatas=[
                chunk["metadata"]
                for chunk in source_chunks
            ],
            embeddings=source_embeddings
        )

    print("Successfully indexed documents:", len(sources))
    print("Total stored chunks:", collection.count())
