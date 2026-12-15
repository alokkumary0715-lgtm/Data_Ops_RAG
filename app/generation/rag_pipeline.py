from app.retrieval.hybrid_retriever import search_hybrid
from app.generation.context import build_context
from app.generation.prompt import build_rag_prompt
from app.generation.llm import generate_response
from app.generation.citations import build_citations
from app.guardrails.validation import (
    validate_retrieval,
    ABSTENTION_MESSAGE,
)


def ask_question(question: str) -> dict:
    retrieved_chunks = search_hybrid(question, top_k=3)

    # Guardrail: validate retrieved evidence
    validation = validate_retrieval(
        question,
        retrieved_chunks,
    )

    if not validation["allowed"]:
        return {
            "question": question,
            "answer": ABSTENTION_MESSAGE,
            "citations": [],
            "abstained": True,
            "reason": validation["reason"],
        }

    context = build_context(retrieved_chunks)

    prompt = build_rag_prompt(question, context)

    result = generate_response(prompt)

    answer = result["answer"]
    model_abstained = (
        "insufficient information" in answer.lower()
    )
    abstained = model_abstained

    citations = [] if abstained else build_citations(retrieved_chunks)

    return {
        "question": question,
        "answer": answer,
        "citations": citations,
        "abstained": abstained,
        "relevance_overlap": validation["overlap"],
        "retrieved_context": context,
        "metrics": {
            "retrieved_chunks": len(retrieved_chunks),
            "context_characters": len(context),
            "generation_latency": result["latency"],
            "model": result["model"],
        },
    }