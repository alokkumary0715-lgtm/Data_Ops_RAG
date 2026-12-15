
from app.retrieval.hybrid_retriever import search_hybrid
from app.generation.context import build_context
from app.generation.prompt import build_rag_prompt
from app.generation.llm import generate_response

question = "Why is my Airflow DAG failing because of PostgreSQL connection timeout?"

# 1. Retrieve relevant chunks
retrieved_chunks = search_hybrid(question, top_k=3)

print("Retrieved chunks:", len(retrieved_chunks))

# 2. Build context dynamically
context = build_context(retrieved_chunks)

print("\n========== RETRIEVED CONTEXT ==========")
print(context)

# 3. Build RAG prompt
prompt = build_rag_prompt(question, context)

# 4. Generate answer
result = generate_response(prompt)

print("\n========== FINAL RAG ANSWER ==========")
print(result["answer"])

print("\n========== METRICS ==========")
print("Retrieved chunks:", len(retrieved_chunks))
print("Context characters:", len(context))
print("Generation latency:", result["latency"], "seconds")
print("Model:", result["model"])
