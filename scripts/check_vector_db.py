
from app.retrieval.vector_store import get_collection


collection = get_collection()

print("Collection name:", collection.name)
print("Total stored chunks:", collection.count())

results = collection.get(
    limit=3,
    include=["documents", "metadatas"]
)

for index, document in enumerate(results["documents"]):

    print("\n-------------------")
    print("Chunk:", index)
    print("Content:", document[:200])
    print("Metadata:", results["metadatas"][index])
