from app.generation.rag import run_rag


def process_chat(query: str, top_k: int = 3) -> dict:

    query = query.strip()

    if not query:
        raise ValueError("Query cannot be empty")

    result = run_rag(
        query=query,
        top_k=top_k
    )

    return result