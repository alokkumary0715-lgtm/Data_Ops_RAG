from app.generation.rag import run_rag
from app.guardrails.input_guard import validate_input

def process_chat(query: str, top_k: int = 3) -> dict:

    query = query.strip()
    validate_input(query)

    if not query:
        raise ValueError("Query cannot be empty")

    result = run_rag(
        query=query,
        top_k=top_k
    )

    return result