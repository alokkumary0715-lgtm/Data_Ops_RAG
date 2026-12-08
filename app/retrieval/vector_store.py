
import chromadb


CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "dataops_knowledge"


def get_collection():
    """
    Create or retrieve the persistent ChromaDB collection.
    """

    client = chromadb.PersistentClient(
        path=CHROMA_PATH
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"}
    )

    return collection


def store_chunks(
    chunks: list[dict],
    embeddings: list[list[float]]
):
    """
    Store chunk content, embeddings and metadata.
    """

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings count mismatch")

    if not chunks:
        return

    collection = get_collection()

    ids = [
        chunk["metadata"]["chunk_id"]
        for chunk in chunks
    ]

    documents = [
        chunk["content"]
        for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"]
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Successfully indexed {len(chunks)} chunks")

    print("Total records in collection:", collection.count())
