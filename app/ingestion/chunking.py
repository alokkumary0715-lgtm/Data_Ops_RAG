
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.ingestion.document_hash import calculate_content_hash
import hashlib


def create_chunk_id(source: str, chunk_index: int, content: str) -> str:
    """
    Generate a deterministic ID for each chunk.
    """

    raw_value = f"{source}_{chunk_index}_{content}"

    return hashlib.sha256(
        raw_value.encode("utf-8")
    ).hexdigest()


def chunk_documents(
    documents: list[dict],
    chunk_size: int = 800,
    chunk_overlap: int = 120
) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len
    )

    all_chunks = []

    for document in documents:

        content = document["content"]
        metadata = document["metadata"]

        # Hash the complete original document
        document_hash = calculate_content_hash(content)

        text_chunks = splitter.split_text(content)

        for index, chunk in enumerate(text_chunks):

            chunk_metadata = {
                **metadata,
                "chunk_index": index,
                "chunk_id": create_chunk_id(
                    metadata["source"], index, chunk
                ),
                "content_hash": document_hash
            }

            all_chunks.append({
                "content": chunk,
                "metadata": chunk_metadata
            })

    return all_chunks
