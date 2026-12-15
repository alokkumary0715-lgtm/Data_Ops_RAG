
from app.generation.rag_pipeline import ask_question

question = "Why is my Airflow DAG failing because of PostgreSQL timeout?"

result = ask_question(question)

print("\n========== QUESTION ==========")
print(result["question"])

print("\n========== ANSWER ==========")
print(result["answer"])

print("\n========== RETRIEVED CONTEXT ==========")
print(result["retrieved_context"])

print("\n========== CITATIONS ==========")
for index, citation in enumerate(result["citations"], start=1):
    print(f"[{index}] {citation['source']}")

print("\n========== METRICS ==========")
for key, value in result["metrics"].items():
    print(f"{key}: {value}")
