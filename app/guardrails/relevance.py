
MAX_VECTOR_DISTANCE = 0.35


def has_relevant_context(retrieved: list[dict]) -> bool:
    if not retrieved:
        return False

    distances = [
        item["vector_distance"]
        for item in retrieved
        if item.get("vector_distance") is not None
    ]

    if not distances:
        return False

    return min(distances) <= MAX_VECTOR_DISTANCE
