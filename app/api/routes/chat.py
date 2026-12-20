import logging
import time

import requests
from app.core.rate_limit import check_rate_limit
from fastapi import APIRouter, HTTPException
from fastapi import Depends
from app.core.security import verify_api_key

from app.api.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import process_chat

logger = logging.getLogger(__name__)

router = APIRouter(
    dependencies=[Depends(check_rate_limit)]
)


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    start_time = time.perf_counter()

    logger.info(
        "Chat request received | top_k=%s",
        request.top_k
    )

    try:

        result = process_chat(
            query=request.query,
            top_k=request.top_k
        )

        response = ChatResponse(**result)

        elapsed = time.perf_counter() - start_time

        logger.info(
            "Chat completed | abstained=%s | latency=%.2fs",
            response.abstained,
            elapsed
        )

        return response

    except ValueError:

        logger.warning("Invalid chat input")

        raise HTTPException(
            status_code=400,
            detail="Invalid query"
        )

    except requests.exceptions.Timeout:

        logger.exception("Upstream request timed out")

        raise HTTPException(
            status_code=504,
            detail="AI service timed out"
        )

    except requests.exceptions.ConnectionError:

        logger.exception("Upstream service unavailable")

        raise HTTPException(
            status_code=503,
            detail="AI service unavailable"
        )

    except Exception:

        logger.exception("RAG pipeline failed")

        raise HTTPException(
            status_code=500,
            detail="RAG processing failed"
        )
