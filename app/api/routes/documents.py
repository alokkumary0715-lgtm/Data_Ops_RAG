import logging
from fastapi import Depends
from app.core.security import verify_api_key
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException
)

from fastapi.concurrency import run_in_threadpool

from app.services.document_service import (
    process_document,
    get_documents
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
    dependencies=[Depends(verify_api_key)]
)


ALLOWED_EXTENSIONS = {".pdf", ".txt", ".md"}
MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    # Validate file type
    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and MD files are supported"
        )

    # Read file
    file_content = await file.read(MAX_FILE_SIZE + 1)

    # Validate empty file
    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Empty file"
        )

    # Validate file size
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds 10 MB limit"
        )

    try:

        result = await run_in_threadpool(
            process_document,
            filename,
            file_content
        )

        return result

    except ValueError as e:

        logger.warning("Document validation failed: %s", e)

        raise HTTPException(
            status_code=400,
            detail="Invalid document content"
        )

    except Exception:

        logger.exception("Document processing failed")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed"
        )


@router.get("/")
def list_documents():

    try:
        return get_documents()

    except Exception:

        logger.exception("Document listing failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve documents"
        )