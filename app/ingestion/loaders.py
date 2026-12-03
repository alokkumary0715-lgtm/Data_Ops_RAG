
from pathlib import Path
from pypdf import PdfReader


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def load_document(file_path: Path) -> dict:
    """
    Load a document and extract its text and metadata.
    """

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(file_path))

        text = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif extension in {".txt", ".md"}:
        text = file_path.read_text(encoding="utf-8")

    else:
        raise ValueError(f"Unsupported file: {extension}")

    return {
        "content": text.strip(),
        "metadata": {
            "source": file_path.name,
            "file_type": extension
        }
    }


def load_documents(directory: str) -> list[dict]:
    """
    Load all supported documents from a directory.
    """

    directory_path = Path(directory)
    documents = []

    for file_path in directory_path.rglob("*"):

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        document = load_document(file_path)

        if document["content"]:
            documents.append(document)

    return documents
