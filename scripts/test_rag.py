
from app.generation.rag import run_rag

query = "Why does an Airflow DAG fail because of PostgreSQL connection timeout?"

result = run_rag(query)

print("\n========== QUESTION ==========")
print(query)

print("\n========== ANSWER ==========")
print(result["answer"])

print("\n========== RETRIEVED CONTEXT ==========")
for item in result["retrieved_context"]:
    print("\nSource:", item["source"])
    print("Content:", item["text"])

print("\n========== CITATIONS ==========")
for citation in result["citations"]:
    print(citation)

print("\n========== METRICS ==========")
for key, value in result["metrics"].items():
    print(f"{key}: {value}")

print("\nAbstained:", result["abstained"])
print("Model:", result.get("model"))

print("\n========== CITATION VALIDATION ==========")

retrieved_sources = {
    item["source"]
    for item in result["retrieved_context"]
}

for citation in result["citations"]:
    print(
        citation,
        "VALID" if citation in retrieved_sources else "INVALID"
    )