
from app.retrieval.hybrid_retriever import search_hybrid
from app.generation.citations import build_citations

question = "Why is my Airflow DAG failing because of PostgreSQL timeout?"

retrieved_chunks = search_hybrid(question, top_k=3)

citations = build_citations(retrieved_chunks)

print("\n========== CITATIONS ==========")

for index, citation in enumerate(citations, start=1):
    print(f"\n[{index}] Source:", citation["source"])
    print("Chunk:", citation["chunk_index"])
    print("Evidence:", citation["content"][:200])
