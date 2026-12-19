import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]

REPORTS = ROOT / "reports"

st.set_page_config(
    page_title="DataOps RAG Evaluation",
    page_icon="📊",
    layout="wide"
)


def load_report(filename):

    path = REPORTS / filename

    if not path.exists():
        st.error(f"Report not found: {filename}")
        st.stop()

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


st.title("📊 DataOps Intelligence")

st.caption(
    "RAG Evaluation and Quality Monitoring Dashboard"
)

if st.sidebar.button("Refresh Reports"):
    st.rerun()


retrieval = load_report(
    "retrieval_results.json"
)

regression = load_report(
    "regression_results.json"
)

summary = retrieval["summary"]

metrics = summary["retrieval_metrics"]

guardrails = summary["guardrail_metrics"]

latency = summary["latency_metrics_seconds"]


# -------------------------------
# Overview
# -------------------------------

st.header("Evaluation Overview")

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Questions",
    summary["total_questions"]
)

col2.metric(
    "Successful Executions",
    summary["successful_executions"]
)

col3.metric(
    "Failed Executions",
    summary["failed_executions"]
)


# -------------------------------
# Dashboard tabs
# -------------------------------

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Retrieval",
    "Guardrails",
    "Latency",
    "Regression",
    "Question Analysis"
])


# -------------------------------
# Retrieval metrics
# -------------------------------

with tab1:

    st.subheader("Retrieval Performance")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Recall@3",
        f"{metrics['recall_at_3']:.2%}"
    )

    c2.metric(
        "Precision@3",
        f"{metrics['precision_at_3']:.2%}"
    )

    c3.metric(
        "MRR@3",
        f"{metrics['mrr_at_3']:.4f}"
    )

    c4.metric(
        "Hit Rate@3",
        f"{metrics['hit_rate_at_3']:.2%}"
    )

    retrieval_df = pd.DataFrame({
        "Metric": [
            "Recall",
            "Precision",
            "MRR",
            "Hit Rate"
        ],
        "Score": [
            metrics["recall_at_3"],
            metrics["precision_at_3"],
            metrics["mrr_at_3"],
            metrics["hit_rate_at_3"]
        ]
    })

    st.bar_chart(
        retrieval_df.set_index("Metric")
    )

    st.caption(
        "Source-level evaluation using "
        "golden dataset relevance labels."
    )


# -------------------------------
# Guardrail metrics
# -------------------------------

with tab2:

    st.subheader("Guardrail Performance")

    c1, c2 = st.columns(2)

    c1.metric(
        "Abstention Flag Accuracy",
        f"{guardrails['abstention_flag_accuracy']:.2%}"
    )

    c2.metric(
        "Unsupported Query Detection",
        f"{guardrails['unsupported_query_detection_rate']:.2%}"
    )

    c3, c4 = st.columns(2)

    c3.metric(
        "False Abstentions",
        guardrails["false_abstentions"]
    )

    c4.metric(
        "Missed Abstentions",
        guardrails["missed_abstentions"]
    )

    mismatches = retrieval.get(
        "abstention_mismatches", []
    )

    if mismatches:

        st.warning(
            "Abstention mismatches: "
            + ", ".join(mismatches)
        )

    else:

        st.success(
            "No abstention flag mismatches"
        )


# -------------------------------
# Latency metrics
# -------------------------------

with tab3:

    st.subheader("Latency Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average",
        f"{latency['average']:.2f}s"
    )

    c2.metric(
        "P50",
        f"{latency['p50']:.2f}s"
    )

    c3.metric(
        "P95",
        f"{latency['p95']:.2f}s"
    )

    latency_df = pd.DataFrame({
        "Metric": [
            "Minimum",
            "Average",
            "P50",
            "P95",
            "Maximum"
        ],
        "Seconds": [
            latency["minimum"],
            latency["average"],
            latency["p50"],
            latency["p95"],
            latency["maximum"]
        ]
    })

    st.bar_chart(
        latency_df.set_index("Metric")
    )


# -------------------------------
# Regression quality gates
# -------------------------------

with tab4:

    st.subheader("Regression Testing")

    if regression["overall_status"] == "PASS":

        st.success("All quality gates passed")

    else:

        st.error("Quality gate failure detected")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Checks",
        regression["total_checks"]
    )

    c2.metric(
        "Passed",
        regression["passed_checks"]
    )

    c3.metric(
        "Failed",
        regression["failed_checks"]
    )

    st.dataframe(
        pd.DataFrame(regression["results"]),
        use_container_width=True
    )


# -------------------------------
# Question-level analysis
# -------------------------------

with tab5:

    st.subheader("Question-Level Evaluation")

    questions = pd.DataFrame(
        retrieval["question_level_results"]
    )

    categories = sorted(
        questions["category"].unique()
    )

    selected = st.selectbox(
        "Filter by Category",
        ["All"] + categories
    )

    if selected != "All":

        questions = questions[
            questions["category"] == selected
        ]

    st.dataframe(
        questions,
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        label="Download Evaluation Report",
        data=json.dumps(
            retrieval,
            indent=2
        ),
        file_name="retrieval_results.json",
        mime="application/json"
    )


st.divider()

st.caption(
    "Offline evaluation dashboard | "
    "Semantic answer evaluation pending | "
    "No live LLM calls"
)