
import re

ABSTENTION_MESSAGE = (
    "Insufficient information in the knowledge base "
    "to answer this question reliably."
)

STOPWORDS = {
    "how", "what", "why", "when", "where",
    "who", "is", "are", "was", "were",
    "do", "does", "did", "my", "the", "a",
    "an", "to", "of", "in", "for", "on",
    "and", "or", "because", "can", "i",
    "with", "it", "this", "configure"
}


def tokenize(text: str) -> set:
    return set(re.findall(r"\b\w+\b", text.lower()))


def validate_retrieval(question, retrieved_chunks):

    if not retrieved_chunks:
        return {
            "allowed": False,
            "reason": "No documents retrieved"
        }

    query_terms = {
        word for word in tokenize(question)
        if len(word) > 2 and word not in STOPWORDS
    }

    retrieved_text = " ".join(
        chunk.get("content", "")
        for chunk in retrieved_chunks
    )

    document_terms = tokenize(retrieved_text)

    matched_terms = query_terms.intersection(document_terms)

    overlap = len(matched_terms) / max(len(query_terms), 1)

    # Require at least one distinctive query term
    distinctive_terms = {
        word for word in query_terms if len(word) >= 6
    }

    anchor_match = bool(
        distinctive_terms.intersection(document_terms)
    )

    allowed = overlap >= 0.30 and anchor_match

    return {
        "allowed": allowed,
        "reason": (
            "Relevant keyword evidence found"
            if allowed
            else "Insufficient keyword evidence"
        ),
        "overlap": round(overlap, 2),
        "matched_terms": sorted(matched_terms)
    }
