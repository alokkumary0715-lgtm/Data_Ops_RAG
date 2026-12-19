from unittest.mock import patch

from fastapi.testclient import TestClient
from app.api.main import app

client = TestClient(app)

def test_chat_success():

    mock_result = {
        "answer": "Check PostgreSQL connection settings.",
        "citations": ["airflow_troubleshooting.md"],
        "abstained": False,
        "model": "qwen2.5:1.5b",
        "metrics": {
            "retrieval_latency": 1.0,
            "generation_latency": 2.0,
            "total_latency": 3.0
        }
    }

    with patch(
        "app.api.routes.chat.process_chat",
        return_value=mock_result
    ):

        response = client.post(
            "/chat",
            json={
                "query": "Airflow connection timeout",
                "top_k": 3
            }
        )

    assert response.status_code == 200
    assert response.json()["abstained"] is False
    assert response.json()["answer"] == mock_result["answer"]

def test_empty_query():

    response = client.post(
        "/chat",
        json={"query": "", "top_k": 3}
    )

    assert response.status_code == 422

def test_invalid_top_k():

    response = client.post(
        "/chat",
        json={"query": "Spark error", "top_k": 100}
    )

    assert response.status_code == 422

def test_internal_error():

    with patch(
        "app.api.routes.chat.process_chat",
        side_effect=RuntimeError("Internal failure")
    ):

        response = client.post(
            "/chat",
            json={"query": "Spark error", "top_k": 3}
        )

    assert response.status_code == 500
    assert response.json()["detail"] == "RAG processing failed"