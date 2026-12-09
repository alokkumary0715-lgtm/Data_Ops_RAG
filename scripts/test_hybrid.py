
from app.retrieval.hybrid_retriever import search_hybrid

queries = [
    "Spark Executor Out Of Memory",
    "Airflow PostgreSQL connection timeout",
    "PostgreSQL maximum connections reached"
]

for query in queries:
    print("\n" + "=" * 60)
    print("QUERY:", query)

    results = search_hybrid(query, top_k=3)

    for rank, result in enumerate(results, start=1):
        print(f"\nRank: {rank}")
        print("Source:", result["metadata"]["source"])
        print("RRF Score:", round(result["rrf_score"], 5))
        print("Content:", result["content"][:200])
