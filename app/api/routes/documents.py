
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents
from app.ingestion.indexing import generate_embeddings
from app.retrieval.vector_store import get_collection, store_chunks


router = APIRouter(prefix="/documents", tags=["Documents"])

DATA_PATH = Path("data/raw")
ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and MD files are supported"
        )

    DATA_PATH.mkdir(parents=True, exist_ok=True)

    file_content = await file.read(MAX_FILE_SIZE + 1)

    if not file_content:
        raise HTTPException(status_code=400, detail="Empty file")

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds 10 MB limit"
        )

    file_path = DATA_PATH / filename
    temp_path = DATA_PATH / f".{Path(filename).stem}.uploading{extension}"

    old_content = file_path.read_bytes() if file_path.exists() else None

    try:
        # 1. Write temporary file
        temp_path.write_bytes(file_content)

        # 2. Load document
        document = load_document(temp_path)
        document["metadata"]["source"] = filename

        # 3. Chunk document
        chunks = chunk_documents([document])

        if not chunks:
            raise ValueError("No text content found in document")

        # 4. Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = generate_embeddings(texts)

        # 5. Replace raw file
        file_path.write_bytes(file_content)

        # 6. Store new chunks in ChromaDB
        store_chunks(chunks, embeddings)

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": filename,
            "chunks_indexed": len(chunks),
            "status": "success"
        }

    except HTTPException:
        raise

    except Exception as e:

        # Restore previous raw file if processing fails
        if old_content is not None:
            file_path.write_bytes(old_content)
        elif file_path.exists():
            file_path.unlink()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )

    finally:
        if temp_path.exists():
            temp_path.unlink()


@router.get("/")
def list_documents():

    collection = get_collection()
    result = collection.get(include=["metadatas"])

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
