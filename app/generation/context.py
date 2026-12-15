
def build_context(retrieved_chunks: list[dict]) -> str:
    if not retrieved_chunks:
        return ""

    context_parts = []

    for index, chunk in enumerate(retrieved_chunks, start=1):
        metadata = chunk["metadata"]

        source = metadata.get("source", "unknown")
        chunk_index = metadata.get("chunk_index", "unknown")
        content = chunk["content"]

        context_parts.append(
            f"""
[Document {index}]
Source: {source}
Chunk: {chunk_index}

Content:
{content}
"""
        )

    return "\n".join(context_parts).strip()
