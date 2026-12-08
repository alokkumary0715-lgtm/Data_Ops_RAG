
from app.retrieval.retriever import search_documents


test_queries = [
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


for test in test_queries:
    print("\n" + "=" * 60)
    print("QUERY:", test["query"])

    results = search_documents(test["query"], top_k=3)

    if not results:
        print("No documents found.")
        continue

    for rank, result in enumerate(results, start=1):
        print(f"\nResult {rank}")
        print("Source:", result["metadata"]["source"])
        print("Distance:", round(result["distance"], 4))
        print("Similarity:", round(result["similarity"], 4))
        print("Content:", result["content"][:200])

    actual_source = results[0]["metadata"]["source"]
    expected_source = test["expected_source"]

    print("\nExpected:", expected_source)
    print("Actual:", actual_source)
    print("Status:", "PASS" if actual_source == expected_source else "CHECK")
