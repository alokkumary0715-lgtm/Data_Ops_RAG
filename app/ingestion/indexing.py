
import requests
import time


OLLAMA_EMBED_URL = "http://localhost:11434/api/embed"
EMBEDDING_MODEL = "nomic-embed-text:latest"


def generate_embeddings(
    texts: list[str],
    batch_size: int = 4
) -> list[list[float]]:
    """
    Convert text into embeddings using Ollama.
    """

    all_embeddings = []

    for start in range(0, len(texts), batch_size):

        batch = texts[start:start + batch_size]

        payload = {
            "model": EMBEDDING_MODEL,
            "input": batch
        }

        start_time = time.perf_counter()

        response = requests.post(
            OLLAMA_EMBED_URL,
            json=payload,
            timeout=120
        )

        response.raise_for_status()

        result = response.json()

        embeddings = result["embeddings"]

        if len(embeddings) != len(batch):
            raise ValueError("Embedding count does not match input count")

        all_embeddings.extend(embeddings)

        elapsed = time.perf_counter() - start_time

        print(
            f"Embedded {len(all_embeddings)}/{len(texts)} texts "
            f"in {elapsed:.2f}s"
        )

    return all_embeddings
