
from app.generation.llm import generate_response

prompt = """
You are a Data Engineering troubleshooting assistant.

Explain why an Airflow DAG might fail
because of a PostgreSQL connection timeout.

Give:
1. Possible root cause
2. Troubleshooting steps
3. Prevention

Keep the answer concise.
"""

result = generate_response(prompt)

print("\n========== LLM RESPONSE ==========")
print(result["answer"])

print("\n========== METRICS ==========")
print("Model:", result["model"])
print("Latency:", result["latency"], "seconds")
