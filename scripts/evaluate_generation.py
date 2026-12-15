
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent

DATASET_PATH = ROOT / "evaluation" / "dataset.json"
REPORT_PATH = ROOT / "reports" / "generation_evaluation.json"

METRICS = [
    "faithfulness",
    "relevance",
    "correctness",
    "citation_accuracy"
]


def get_score(metric):
    while True:
        score = input(f"{metric} (0/1): ").strip()

        if score in ("0", "1"):
            return int(score)

        print("Please enter 0 or 1.")


def evaluate():

    with open(DATASET_PATH, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    if not dataset:
        print("Dataset is empty. Nothing to evaluate.")
        return

    results = []
    skipped = []
    abstention_results = []

    for record in dataset:

        print("\n" + "=" * 60)
        print(f"Question: {record['question']}")

        generated_answer = record.get("generated_answer", "").strip()

        # Never evaluate an empty generated answer
        if not generated_answer:
            print("SKIPPED: Generated answer is empty.")
            skipped.append(record["id"])
            continue

        print("\nExpected Answer:")
        print(record["expected_answer"])

        print("\nExpected Source:")
        print(record.get("expected_source"))

        print("\nGenerated Answer:")
        print(generated_answer)

        print("\nRetrieved Context:")
        for context in record.get("retrieved_context", []):
            print(f"Source: {context['source']}")
            print(context["text"])

        # Check abstention behaviour automatically
        if "abstained" in record:
            expected_abstention = (
                record.get("expected_source") is None
            )
            actual_abstention = record["abstained"]

            abstention_correct = (
                expected_abstention == actual_abstention
            )

            abstention_results.append(int(abstention_correct))

            print("\nExpected abstention:", expected_abstention)
            print("Actual abstention:", actual_abstention)
            print("Abstention correct:", abstention_correct)

        print("\nManual Evaluation:")
        print("Give 1 only when the criterion is satisfied.")

        scores = {}

        for metric in METRICS:
            scores[metric] = get_score(metric)

        average = sum(scores.values()) / len(METRICS)

        results.append({
            "id": record["id"],
            "question": record["question"],
            "scores": scores,
            "average_score": round(average, 2)
        })

    total = len(results)

    if total == 0:
        print("\nNo records were evaluated.")
        print("Skipped records:", skipped)
        return

    summary = {
        metric: round(
            sum(r["scores"][metric] for r in results) / total,
            2
        )
        for metric in METRICS
    }

    report = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(dataset),
        "evaluated_records": total,
        "skipped_records": len(skipped),
        "skipped_ids": skipped,
        "summary": summary,
        "abstention_accuracy": (
            round(sum(abstention_results) / len(abstention_results), 2)
            if abstention_results else None
        ),
        "overall_score": round(
            sum(summary.values()) / len(METRICS), 2
        ),
        "results": results
    }

    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== EVALUATION REPORT ==========")
    print("Total records:", len(dataset))
    print("Evaluated:", total)
    print("Skipped:", len(skipped))
    print("Summary:", summary)
    print("Abstention accuracy:", report["abstention_accuracy"])
    print("Overall score:", report["overall_score"])
    print("Report:", REPORT_PATH)


if __name__ == "__main__":
    evaluate()
