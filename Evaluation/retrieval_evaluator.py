import json
import math
from pathlib import Path
from statistics import mean, median


DATASET_PATH = Path(
    "Evaluation/evaluation_dataset.json"
)

REPORT_PATH = Path(
    "reports/retrieval_results.json"
)

TOP_K = 3


def load_dataset():

    with DATASET_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        return json.load(file)


def recall_at_k(expected, retrieved, k):

    expected = set(expected)

    if not expected:
        return 0.0

    relevant = expected.intersection(
        retrieved[:k]
    )

    return len(relevant) / len(expected)


def precision_at_k(expected, retrieved, k):

    relevant = set(expected).intersection(
        retrieved[:k]
    )

    return len(relevant) / k


def reciprocal_rank(expected, retrieved, k):

    expected = set(expected)

    for rank, source in enumerate(
        retrieved[:k], start=1
    ):

        if source in expected:
            return 1 / rank

    return 0.0


def hit_rate(expected, retrieved, k):

    relevant = set(expected).intersection(
        retrieved[:k]
    )

    return int(bool(relevant))


def percentile(values, p):

    if not values:
        return None

    ordered = sorted(values)

    rank = (len(ordered) - 1) * p / 100

    lower = math.floor(rank)
    upper = math.ceil(rank)

    if lower == upper:
        return ordered[lower]

    return (
        ordered[lower]
        + (ordered[upper] - ordered[lower])
        * (rank - lower)
    )


def evaluate_retrieval():

    dataset = load_dataset()

    successful = [
        record for record in dataset
        if record["status"] == "success"
    ]

    answerable = [
        record for record in successful
        if not record["expected_abstention"]
    ]

    unanswerable = [
        record for record in successful
        if record["expected_abstention"]
    ]

    if not successful or not answerable:
        raise ValueError(
            "Insufficient evaluation records"
        )

    details = []

    for record in answerable:

        expected = record["expected_sources"]

        retrieved = record.get(
            "retrieved_sources", []
        )

        if record.get("top_k") != TOP_K:
            raise ValueError(
                f"Top K mismatch: {record['id']}"
            )

        if not expected:
            raise ValueError(
                f"Missing expected sources: {record['id']}"
            )

        if (
            record.get("retrieved_contexts")
            and not retrieved
        ):
            raise ValueError(
                f"Missing source metadata: {record['id']}"
            )

        details.append({
            "id": record["id"],
            "category": record["category"],
            "question": record["user_input"],
            "expected_sources": expected,
            "retrieved_sources": retrieved,
            "recall_at_3": recall_at_k(
                expected, retrieved, TOP_K
            ),
            "precision_at_3": precision_at_k(
                expected, retrieved, TOP_K
            ),
            "reciprocal_rank": reciprocal_rank(
                expected, retrieved, TOP_K
            ),
            "hit": hit_rate(
                expected, retrieved, TOP_K
            )
        })

    correct_abstentions = sum(
        record["expected_abstention"]
        == record["abstained"]
        for record in successful
    )

    true_abstentions = sum(
        record["abstained"]
        for record in unanswerable
    )

    false_abstentions = sum(
        record["abstained"]
        for record in answerable
    )

    latencies = [
        record["metrics"]["total_latency"]
        for record in successful
        if "total_latency" in record.get(
            "metrics", {}
        )
    ]

    summary = {
        "total_questions": len(dataset),
        "successful_executions": len(successful),
        "failed_executions": (
            len(dataset) - len(successful)
        ),
        "answerable_questions": len(answerable),
        "unanswerable_questions": len(unanswerable),
        "top_k": TOP_K,

        "retrieval_metrics": {
            "recall_at_3": round(
                mean(d["recall_at_3"] for d in details), 4
            ),
            "precision_at_3": round(
                mean(d["precision_at_3"] for d in details), 4
            ),
            "mrr_at_3": round(
                mean(d["reciprocal_rank"] for d in details), 4
            ),
            "hit_rate_at_3": round(
                mean(d["hit"] for d in details), 4
            )
        },

        "guardrail_metrics": {
            "abstention_flag_accuracy": round(
                correct_abstentions / len(successful), 4
            ),
            "unsupported_query_detection_rate": (
                round(
                    true_abstentions / len(unanswerable), 4
                )
                if unanswerable else None
            ),
            "false_abstentions": false_abstentions,
            "missed_abstentions": (
                len(unanswerable) - true_abstentions
            )
        },

        "latency_metrics_seconds": {
            "sample_count": len(latencies),
            "average": (
                round(mean(latencies), 2)
                if latencies else None
            ),
            "minimum": (
                min(latencies) if latencies else None
            ),
            "maximum": (
                max(latencies) if latencies else None
            ),
            "p50": (
                round(median(latencies), 2)
                if latencies else None
            ),
            "p95": (
                round(percentile(latencies, 95), 2)
                if latencies else None
            )
        }
    }

    failed_retrievals = [
        detail["id"]
        for detail in details
        if detail["recall_at_3"] < 1
    ]

    abstention_mismatches = [
        record["id"]
        for record in successful
        if record["expected_abstention"]
        != record["abstained"]
    ]

    report = {
        "summary": summary,
        "incomplete_retrievals": failed_retrievals,
        "abstention_mismatches": abstention_mismatches,
        "question_level_results": details
    }

    REPORT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_PATH.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\n========== RETRIEVAL EVALUATION ==========")

    print(json.dumps(summary, indent=2))

    print(
        "\nIncomplete retrievals:",
        failed_retrievals
    )

    print(
        "Abstention mismatches:",
        abstention_mismatches
    )

    print("\nReport saved:", REPORT_PATH)


if __name__ == "__main__":
    evaluate_retrieval()