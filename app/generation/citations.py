
def validate_citations(
    answer: str,
    retrieved: list[dict]
) -> list[str]:

    if not answer.strip():
        return []

    citations = []

    for item in retrieved:
        source = item.get("metadata", {}).get("source")

        if source and source not in citations:
            citations.append(source)

    return citations
