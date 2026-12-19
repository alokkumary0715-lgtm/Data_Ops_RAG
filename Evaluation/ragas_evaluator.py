import os
import json
import time
import math
from pathlib import Path

os.environ["RAGAS_DO_NOT_TRACK"] = "true"
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from ragas import evaluate, EvaluationDataset
from ragas.metrics import Faithfulness
from ragas.llms import LangchainLLMWrapper
from ragas.run_config import RunConfig
from langchain_ollama import ChatOllama


DATASET_PATH = Path(
    "evaluation/evaluation_dataset.json"
)

REPORT_PATH = Path(
    "reports/ragas_smoke_test.json"
)

JUDGE_MODEL = "qwen2.5:1.5b"


def load_dataset():

    with DATASET_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        records = json.load(file)

    records = [
        record for record in records
        if record["status"] == "success"
        and not record["expected_abstention"]
        and not record["abstained"]
    ]

    # Smoke test: only one question
    records = records[:1]

    if not records:
        raise ValueError("No eligible records found")

    samples = [
        {
            "user_input": record["user_input"],
            "response": record["response"],
            "retrieved_contexts": record["retrieved_contexts"],
            "reference": record["reference"]
        }
        for record in records
    ]

    return EvaluationDataset.from_list(samples)


def evaluate_rag():

    dataset = load_dataset()

    judge = ChatOllama(
        model=JUDGE_MODEL,
        base_url="http://localhost:11434",
        temperature=0,
        num_predict=1024,
        num_ctx=4096
    )

    evaluator_llm = LangchainLLMWrapper(judge)

    run_config = RunConfig(
        timeout=300,
        max_workers=1,
        max_retries=1
    )

    print("\n========== RAGAS EVALUATION ==========")
    print("Judge:", JUDGE_MODEL)
    print("Questions:", len(dataset))
    print("Metric: Faithfulness")

    start = time.perf_counter()

    result = evaluate(
        dataset=dataset,
        metrics=[Faithfulness()],
        llm=evaluator_llm,
        run_config=run_config,
        raise_exceptions=True
    )

    elapsed = time.perf_counter() - start

    dataframe = result.to_pandas()

    score = float(
        dataframe["faithfulness"].mean()
    )

    if not math.isfinite(score):
        raise ValueError("Invalid faithfulness score")

    report = {
        "judge_model": JUDGE_MODEL,
        "questions_evaluated": len(dataset),
        "faithfulness": round(score, 4),
        "evaluation_time_seconds": round(elapsed, 2)
    }

    REPORT_PATH.parent.mkdir(
        parents=True, exist_ok=True
    )

    with REPORT_PATH.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=2)

    print("\n========== EVALUATION RESULT ==========")

    print(json.dumps(report, indent=2))
    print("Report saved:", REPORT_PATH)


if __name__ == "__main__":
    evaluate_rag()