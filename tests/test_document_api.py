from unittest.mock import patch

from fastapi.testclient import TestClient
from app.api.main import app

client = TestClient(app)

def test_document_list():

    mock_result = {
        "total_documents": 1,
        "documents": [
            {"filename": "test.md"}
        ]
    }

    with patch(
        "app.api.routes.documents.get_documents",
        return_value=mock_result
    ):

        response = client.get("/documents/")

    assert response.status_code == 200
    assert response.json()["total_documents"] == 1

def test_document_upload():

    mock_result = {
        "message": "Document uploaded and indexed successfully",
        "filename": "test.md",
        "chunks_indexed": 1,
        "status": "success"
    }

    with patch(
        "app.api.routes.documents.process_document",
        return_value=mock_result
    ):

        response = client.post(
            "/documents/upload",
            files={
                "file": (
                    "test.md",
                    b"Spark troubleshooting guide",
                    "text/markdown"
                )
            }
        )

    assert response.status_code == 200
    assert response.json()["status"] == "success"

def test_invalid_file():

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.exe",
                b"invalid content",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400

def test_empty_file():

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400