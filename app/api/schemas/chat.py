from fastapi import APIRouter, HTTPException

from app.api.schemas.chat import ChatRequest, ChatResponse
from app.generation.rag import run_rag

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        result = run_rag(
            query=request.query,
            top_k=request.top_k
        )

        return ChatResponse(
            answer=result["answer"],
            citations=result["citations"],
            abstained=result["abstained"],
            model=result["model"],
            metrics=result["metrics"]
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"RAG processing failed: {str(e)}"
        )