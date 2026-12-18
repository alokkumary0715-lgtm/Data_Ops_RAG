from pathlib import Path
from tempfile import NamedTemporaryFile

from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents
from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import (
    get_collection,
    store_chunks
)

DATA_PATH = Path("data/raw")


def process_document(
    filename: str,
    file_content: bytes
) -> dict:

    DATA_PATH.mkdir(parents=True, exist_ok=True)

    extension = Path(filename).suffix.lower()
    file_path = DATA_PATH / filename

    old_content = (
        file_path.read_bytes()
        if file_path.exists()
        else None
    )

    temp_path = None
    file_updated = False

    try:
        with NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:

            temp_path = Path(temp_file.name)
            temp_file.write(file_content)

        # 1. Load document
        document = load_document(temp_path)
        document["metadata"]["source"] = filename

        # 2. Create chunks
        chunks = chunk_documents([document])

        if not chunks:
            raise ValueError(
                "No text content found in document"
            )

        # 3. Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        # 4. Save original document
        file_updated = True
        file_path.write_bytes(file_content)

        # 5. Store embeddings in ChromaDB
        store_chunks(chunks, embeddings)

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": filename,
            "chunks_indexed": len(chunks),
            "status": "success"
        }

    except Exception:

        # Restore previous raw file on failure
        if file_updated:
            if old_content is not None:
                file_path.write_bytes(old_content)

            elif file_path.exists():
                file_path.unlink()

        raise

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def get_documents() -> dict:

    collection = get_collection()

    result = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in result["metadatas"] or []:

        source = metadata.get("source")

        if source:
            documents[source] = {
                "filename": source,
                "file_type": metadata.get("file_type"),
                "content_hash": metadata.get("content_hash")
            }

    return {
        "total_documents": len(documents),
        "documents": list(documents.values())
    }