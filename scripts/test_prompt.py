
from app.generation.llm import generate_response
from app.generation.prompt import build_rag_prompt

context = """
Source: airflow_troubleshooting.md

Problem:
Airflow DAG fails because PostgreSQL connection times out.

Possible causes:
- PostgreSQL server is overloaded.
- Network connectivity issues.
- Connection pool exhaustion.

Troubleshooting:
- Check PostgreSQL server availability.
- Verify connection parameters.
- Check active database connections.
"""

question = "Why is my Airflow DAG failing with PostgreSQL timeout?"

prompt = build_rag_prompt(question, context)

result = generate_response(prompt)

print("\n========== RAG ANSWER ==========")
print(result["answer"])

print("\n========== METRICS ==========")
print("Latency:", result["latency"], "seconds")
print("Model:", result["model"])
