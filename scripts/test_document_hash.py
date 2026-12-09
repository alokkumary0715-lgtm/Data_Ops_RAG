
from app.ingestion.document_hash import calculate_content_hash

document_v1 = "Airflow DAG failed due to PostgreSQL timeout."
document_v2 = "Airflow DAG failed due to PostgreSQL timeout."
document_v3 = "Airflow DAG failed due to scheduler timeout."

hash_1 = calculate_content_hash(document_v1)
hash_2 = calculate_content_hash(document_v2)
hash_3 = calculate_content_hash(document_v3)

print("Hash 1:", hash_1)
print("Hash 2:", hash_2)
print("Hash 3:", hash_3)

print("\nSame content:", hash_1 == hash_2)
print("Changed content:", hash_1 != hash_3)
