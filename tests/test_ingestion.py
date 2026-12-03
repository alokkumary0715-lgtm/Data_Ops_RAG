
from app.ingestion.loaders import load_documents


def test_load_documents():

    documents = load_documents("data/raw")

    assert len(documents) >= 3

    for document in documents:
        assert document["content"]
        assert document["metadata"]["source"]
        assert document["metadata"]["file_type"]



from app.ingestion.chunking import chunk_documents


def test_chunk_documents():

    documents = [
        {
            "content": "Airflow troubleshooting. " * 150,
            "metadata": {
                "source": "airflow.md",
                "file_type": ".md"
            }
        }
    ]

    chunks = chunk_documents(
        documents,
        chunk_size=800,
        chunk_overlap=120
    )

    assert len(chunks) > 1

    for chunk in chunks:
        assert chunk["content"]
        assert chunk["metadata"]["source"] == "airflow.md"
        assert "chunk_index" in chunk["metadata"]
        assert "chunk_id" in chunk["metadata"]
        assert len(chunk["content"]) <= 800


def test_chunk_ids_are_unique():

    documents = [
        {
            "content": "PostgreSQL connection troubleshooting. " * 100,
            "metadata": {
                "source": "postgresql.md",
                "file_type": ".md"
            }
        }
    ]

    chunks = chunk_documents(documents)

    chunk_ids = [
        chunk["metadata"]["chunk_id"]
        for chunk in chunks
    ]

    assert len(chunk_ids) == len(set(chunk_ids))

