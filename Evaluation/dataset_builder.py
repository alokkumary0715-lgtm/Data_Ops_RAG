import json
import time
from pathlib import Path

from app.generation.rag import run_rag


GOLDEN_DATASET = Path("evaluation/golden_dataset.json")
OUTPUT_PATH = Path("evaluation/evaluation_dataset.json")

TOP_K = 3


def load_dataset():

    with GOLDEN_DATASET.open(
        "r", encoding="utf-8"
    ) as file:

        return json.load(file)


def save_results(results):

    OUTPUT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    with OUTPUT_PATH.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=2,
            ensure_ascii=False
        )


def extract_contexts(retrieved):

    contexts = []
    sources = []

    for item in retrieved:

        if isinstance(item, str):

            contexts.append(item)

        elif isinstance(item, dict):

            content = (
                item.get("content")
                or item.get("text")
                or item.get("document")
            )

            if isinstance(content, str) and content.strip():
                contexts.append(content)

            metadata = item.get("metadata") or {}

            source = (
                metadata.get("source")
                or item.get("source")
            )

            if source:
                sources.append(source)

    return contexts, sources


def build_dataset():

    dataset = load_dataset()

    results = []
    start_time = time.perf_counter()

    print("\n========== DATASET BUILDER ==========")
    print("Total questions:", len(dataset))
    print("Top K:", TOP_K)

    for index, record in enumerate(dataset, start=1):

        print(
            f"\n[{index}/{len(dataset)}] "
            f"{record['id']}"
        )

        print("Question:", record["user_input"])

        try:

            result = run_rag(
                query=record["user_input"],
                top_k=TOP_K
            )

            retrieved = result.get(
                "retrieved_context", []
            ) or []

            contexts, sources = extract_contexts(
                retrieved
            )

            if not contexts and not result.get("abstained"):
                raise ValueError(
                    "Retrieved context is missing. "
                    "Check RAG pipeline output."
                )

            evaluation_record = {
                **record,
                "response": result["answer"],
                "retrieved_contexts": contexts,
                "retrieved_sources": sources,
                "citations": result.get("citations", []),
                "abstained": result["abstained"],
                "metrics": result.get("metrics", {}),
                "model": result.get("model"),
                "top_k": TOP_K,
                "status": "success"
            }

            print("Abstained:", result["abstained"])
            print("Retrieved contexts:", len(contexts))
            print(
                "Latency:",
                result.get("metrics", {}).get(
                    "total_latency"
                )
            )

        except Exception as error:

            evaluation_record = {
                **record,
                "status": "failed",
                "error": str(error)
            }

            print("FAILED:", error)

        results.append(evaluation_record)

        # Save after every question
        save_results(results)

    successful = sum(
        record["status"] == "success"
        for record in results
    )

    failed = len(results) - successful

    elapsed = time.perf_counter() - start_time

    print("\n========== BUILD SUMMARY ==========")

    print("Total questions:", len(dataset))
    print("Successful:", successful)
    print("Failed:", failed)
    print("Total time:", round(elapsed, 2), "seconds")
    print("Dataset saved:", OUTPUT_PATH)


if __name__ == "__main__":
    build_dataset()