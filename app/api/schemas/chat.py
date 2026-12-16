
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    query: str = Field(
        min_length=3,
        max_length=1000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )


class ChatResponse(BaseModel):
    answer: str
    citations: list[str]
    abstained: bool
    model: str | None
    metrics: dict[str, float]
