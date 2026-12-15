
from app.retrieval.hybrid_retriever import search_hybrid

queries = [
    "Why does an Airflow DAG fail because of PostgreSQL connection timeout?",
    "How can I fix Kafka consumer lag?"
]

for query in queries:
    print(f"\nQuery: {query}")
    results = search_hybrid(query=query, top_k=5)

    for index, item in enumerate(results, start=1):
        print("\nRank:", index)
        print("Source:", item["metadata"]["source"])
        print("RRF:", round(item["rrf_score"], 6))
        print("BM25:", round(item["bm25_score"], 6))
        print("Vector Distance:", item["vector_distance"])

