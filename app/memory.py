from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from sentence_transformers import SentenceTransformer
import uuid
import os

# 🔥 CONFIG
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")

client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")

COLLECTION = "memory_v2"   # ✅ FIXED
VECTOR_SIZE = 384


# ✅ CREATE COLLECTION (SAFE)
def create_collection():
    collections = client.get_collections().collections
    existing = [c.name for c in collections]

    if COLLECTION not in existing:
        print(f"🆕 Creating collection: {COLLECTION}")

        client.create_collection(
            collection_name=COLLECTION,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )
    else:
        print(f"✅ Collection exists: {COLLECTION}")


# 🔹 Embed text
def embed(text: str):
    return model.encode(text, normalize_embeddings=True).tolist()


# 🔹 Save memory
def save_memory(text: str, user_id: str):
    try:
        create_collection()  # 🔥 ensure exists

        vector = embed(text)

        client.upsert(
            collection_name=COLLECTION,   # ✅ FIXED
            points=[
                {
                    "id": str(uuid.uuid4()),
                    "vector": vector,
                    "payload": {
                        "text": text,
                        "user_id": user_id
                    }
                }
            ]
        )

        print(f"💾 Saved to {COLLECTION}")

    except Exception as e:
        print(f"❌ save_memory error: {e}")


# 🔹 Search memory
def search_memory(query: str, user_id: str):
    try:
        create_collection()  # 🔥 ensure exists

        vector = embed(query)

        results = client.query_points(
            collection_name=COLLECTION,   # ✅ FIXED
            query=vector,
            limit=3,
            query_filter={
                "must": [
                    {
                        "key": "user_id",
                        "match": {"value": user_id}
                    }
                ]
            }
        )

        print(f"🔍 Searching in {COLLECTION}")

        return [r.payload["text"] for r in results.points]

    except Exception as e:
        print(f"❌ search_memory error: {e}")
        return []


# ✅ RUN ON STARTUP
print(f"🚀 USING COLLECTION: {COLLECTION}")
create_collection()