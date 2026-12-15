
from app.generation.rag_pipeline import ask_question

questions = [
    "Why is my Airflow DAG failing because of PostgreSQL timeout?",
    "How do I configure Kubernetes autoscaling?"
]

for question in questions:

    result = ask_question(question)

    print("\nQUESTION:", question)
    print("ANSWER:", result["answer"])
    print("ABSTAINED:", result["abstained"])

    if result["abstained"]:
        print("REASON:", result["reason"])
    else:
        print("CITATIONS:", [
            citation["source"]
            for citation in result["citations"]
        ])
