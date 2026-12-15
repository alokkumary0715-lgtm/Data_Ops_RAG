
from app.generation.rag import run_rag

query = "How do I configure Kubernetes autoscaling?"

result = run_rag(query)

print("\n========== QUESTION ==========")
print(query)

print("\n========== ANSWER ==========")
print(result["answer"])

print("\n========== CITATIONS ==========")
for citation in result["citations"]:
    print(citation)

print("\n========== ABSTENTION ==========")
print(result["abstained"])

print("\n========== METRICS ==========")
for key, value in result["metrics"].items():
    print(f"{key}: {value}")
