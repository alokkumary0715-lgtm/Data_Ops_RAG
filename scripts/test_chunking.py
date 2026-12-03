
from app.ingestion.loaders import load_documents
from app.ingestion.chunking import chunk_documents


documents = load_documents("data/raw")

chunks = chunk_documents(documents)

print("Total documents:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\n-----------------------------")
    print("Source:", chunk["metadata"]["source"])
    print("Chunk:", chunk["metadata"]["chunk_index"])
    print("Characters:", len(chunk["content"]))
    print("Content:", chunk["content"][:250])


sizes = [len(chunk["content"]) for chunk in chunks]

print("\n--- CHUNKING METRICS ---")
print("Total documents:", len(documents))
print("Total chunks:", len(chunks))
print("Average chunk size:", round(sum(sizes) / len(sizes), 2))
print("Maximum chunk size:", max(sizes))
print("Minimum chunk size:", min(sizes))