
def validate_citations(
    answer: str,
    retrieved: list[dict]
) -> list[str]:

    answer_lower = answer.lower()

    citations = []

    for item in retrieved:
        source = item["metadata"]["source"]

        # Check whether the answer explicitly mentions this filename
        if source.lower() in answer_lower:
            citations.append(source)

    return list(dict.fromkeys(citations))
