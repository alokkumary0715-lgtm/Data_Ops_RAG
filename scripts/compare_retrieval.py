
from rank_bm25 import BM25Okapi
import re

from app.retrieval.retriever import search_documents
from app.retrieval.hybrid_retriever import search_hybrid
from app.retrieval.vector_store import get_collection


DATASET = [
    {
        "query": "Why is my Spark job failing due to executor memory?",
        "expected": "pyspark_troubleshooting.md"
    },
    {
        "query": "Airflow cannot connect to PostgreSQL and task times out.",
        "expected": "airflow_troubleshooting.md"
    },
    {
        "query": "PostgreSQL refuses new connections because max connections reached.",
        "expected": "postgresql_troubleshooting.md"
    }
]


def tokenize(text):
    return re.findall(r"\b\w+\b", text.lower())


def search_bm25(query, top_k=3):
    collection = get_collection()

    stored = collection.get(
        include=["documents", "metadatas"]
    )

    docs = stored["documents"]
    metadata = stored["metadatas"]
    ids = stored["ids"]

    if not docs:
        return []

    bm25 = BM25Okapi([tokenize(doc) for doc in docs])
    scores = bm25.get_scores(tokenize(query))

    ranking = sorted(
        range(len(docs)),
        key=lambda i: scores[i],
        reverse=True
    )[:top_k]

    return [
        {"metadata": metadata[i], "content": docs[i]}
        for i in ranking
    ]


def calculate_metrics(retrieved, expected, k):
    sources = [
        item["metadata"]["source"]
        for item in retrieved[:k]
    ]

    relevant = sum(source == expected for source in sources)

    recall = 1 if relevant > 0 else 0
    precision = relevant / k if k else 0

    reciprocal_rank = 0
    for rank, source in enumerate(sources, start=1):
        if source == expected:
            reciprocal_rank = 1 / rank
            break

    return recall, precision, reciprocal_rank


def evaluate():
    methods = {
        "Dense": lambda q: search_documents(q, top_k=3),
        "BM25": lambda q: search_bm25(q, top_k=3),
        "Hybrid": lambda q: search_hybrid(q, top_k=3)
    }

    for method_name, search_function in methods.items():
        recall_total = 0
        precision_total = 0
        mrr_total = 0

        print(f"\n========== {method_name} ==========")

        for item in DATASET:
            results = search_function(item["query"])

            recall, precision, mrr = calculate_metrics(
                results,
                item["expected"],
                3
            )

            recall_total += recall
            precision_total += precision
            mrr_total += mrr

            print(
                f"{item['expected']} | "
                f"Recall={recall} | "
                f"Precision={precision:.3f} | "
                f"RR={mrr:.3f}"
            )

        total = len(DATASET)

        print("Recall@3:", round(recall_total / total, 3))
        print("Precision@3:", round(precision_total / total, 3))
        print("MRR:", round(mrr_total / total, 3))


if __name__ == "__main__":
    evaluate()
