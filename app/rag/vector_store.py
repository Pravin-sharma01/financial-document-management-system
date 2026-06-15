from qdrant_client import QdrantClient

client = QdrantClient(
    url="http://127.0.0.1:6333",
    timeout=60,
    check_compatibility=False
)

#Created Collection 

from qdrant_client.models import (
    VectorParams,
    Distance
)

def create_collection():

    collections = client.get_collections()

    existing = [
        c.name
        for c in collections.collections
    ]

    if "financial_docs" not in existing:

        client.create_collection(
            collection_name="financial_docs",
            vectors_config=VectorParams(
                size=768,
                distance=Distance.COSINE
            )
        )