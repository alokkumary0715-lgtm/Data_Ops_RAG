
from app.retrieval.hybrid_retriever import search_hybrid

questions = [
    "Why is my Airflow DAG failing because of PostgreSQL timeout?",
    "How do I configure Kubernetes autoscaling?"
]

for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION:", question)

    results = search_hybrid(question, top_k=3)

    for index, result in enumerate(results, start=1):
        print(f"\nRank: {index}")
        print("Source:", result["metadata"]["source"])
        print("RRF Score:", result["rrf_score"])
        print("Content:", result["content"][:150])
