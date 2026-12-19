import json
import math
import sys
from pathlib import Path


BASELINE_PATH = Path(
    "reports/baseline_results.json"
)

CURRENT_PATH = Path(
    "reports/retrieval_results.json"
)

REPORT_PATH = Path(
    "reports/regression_results.json"
)


QUALITY_GATES = {
    "recall_at_3": {
        "group": "retrieval_metrics",
        "threshold": 0.95,
        "operator": ">="
    },
    "mrr_at_3": {
        "group": "retrieval_metrics",
        "threshold": 0.90,
        "operator": ">="
    },
    "abstention_flag_accuracy": {
        "group": "guardrail_metrics",
        "threshold": 0.95,
        "operator": ">="
    },
    "p95": {
        "group": "latency_metrics_seconds",
        "threshold": 40.0,
        "operator": "<="
    }
}


def load_report(path):

    with path.open(
        "r", encoding="utf-8"
    ) as file:

        return json.load(file)["summary"]


def check_metric(value, threshold, operator):

    if value is None:
        return False

    if not math.isfinite(value):
        return False

    if operator == ">=":
        return value >= threshold

    if operator == "<=":
        return value <= threshold

    raise ValueError("Invalid operator")


def run_regression_tests():

    baseline = load_report(BASELINE_PATH)

    current = load_report(CURRENT_PATH)

    results = []

    print("\n========== REGRESSION TESTING ==========\n")

    # Check evaluation completeness
    complete = (
        current["failed_executions"] == 0
        and current["total_questions"]
        == baseline["total_questions"]
        and current["successful_executions"]
        == current["total_questions"]
        and current["top_k"] == baseline["top_k"]
        and current["answerable_questions"]
        == baseline["answerable_questions"]
        and current["latency_metrics_seconds"]["sample_count"]
        == current["successful_executions"]
    )

    results.append({
        "metric": "evaluation_completeness",
        "passed": complete
    })

    print(
        "Evaluation completeness:",
        "PASS" if complete else "FAIL"
    )

    for metric, config in QUALITY_GATES.items():

        group = config["group"]

        old_value = baseline[group][metric]

        new_value = current[group][metric]

        threshold = config["threshold"]

        operator = config["operator"]

        passed = check_metric(
            new_value,
            threshold,
            operator
        )

        delta = (
            round(new_value - old_value, 4)
            if new_value is not None
            and old_value is not None
            else None
        )

        results.append({
            "metric": metric,
            "baseline": old_value,
            "current": new_value,
            "delta": delta,
            "threshold": threshold,
            "operator": operator,
            "passed": passed
        })

        print(f"\nMetric: {metric}")
        print(f"Baseline: {old_value}")
        print(f"Current: {new_value}")
        print(f"Change: {delta}")
        print(f"Required: {operator} {threshold}")
        print("Status:", "PASS" if passed else "FAIL")

    passed_count = sum(
        result["passed"]
        for result in results
    )

    all_passed = passed_count == len(results)

    report = {
        "total_checks": len(results),
        "passed_checks": passed_count,
        "failed_checks": len(results) - passed_count,
        "overall_status": (
            "PASS" if all_passed else "FAIL"
        ),
        "results": results
    }

    REPORT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_PATH.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=2)

    print("\n========== FINAL RESULT ==========")

    print(json.dumps(report, indent=2))

    print("\nReport saved:", REPORT_PATH)

    return all_passed


if __name__ == "__main__":

    success = run_regression_tests()

    sys.exit(0 if success else 1)