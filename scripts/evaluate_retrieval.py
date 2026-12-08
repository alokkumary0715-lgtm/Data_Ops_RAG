
from app.retrieval.retriever import search_documents


evaluation_dataset = [
    {
        "query": "Why is my Spark job failing due to executor memory?",
        "expected_source": "pyspark_troubleshooting.md"
    },
    {
        "query": "Airflow cannot connect to PostgreSQL and task times out.",
        "expected_source": "airflow_troubleshooting.md"
    },
    {
        "query": "PostgreSQL refuses new connections because max connections reached.",
        "expected_source": "postgresql_troubleshooting.md"
    }
]


def evaluate_retrieval(dataset, k=3):
    total = len(dataset)
    recall_sum = 0
    reciprocal_rank_sum = 0
    precision_sum = 0

    for item in dataset:
        results = search_documents(item["query"], top_k=k)

        retrieved_sources = [
            result["metadata"]["source"]
            for result in results
        ]

        expected = item["expected_source"]

        relevant_count = retrieved_sources.count(expected)

        recall = 1 if relevant_count > 0 else 0
        precision = relevant_count / k if k else 0

        reciprocal_rank = 0
        for rank, source in enumerate(retrieved_sources, start=1):
            if source == expected:
                reciprocal_rank = 1 / rank
                break

        recall_sum += recall
        precision_sum += precision
        reciprocal_rank_sum += reciprocal_rank

        print("\nQuery:", item["query"])
        print("Retrieved:", retrieved_sources)
        print("Expected:", expected)
        print("Recall:", recall)
        print("Reciprocal Rank:", round(reciprocal_rank, 3))

    print("\n========== EVALUATION SUMMARY ==========")
    print("Queries:", total)
    print("Recall@K:", round(recall_sum / total, 3))
    print("Precision@K:", round(precision_sum / total, 3))
    print("MRR:", round(reciprocal_rank_sum / total, 3))


if __name__ == "__main__":
    evaluate_retrieval(evaluation_dataset, k=3)
