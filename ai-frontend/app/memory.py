from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance
from sentence_transformers import SentenceTransformer
import os

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")

client = QdrantClient(url=QDRANT_URL)
model = SentenceTransformer("all-MiniLM-L6-v2")

COLLECTION = "memory_v2"
VECTOR_SIZE = 384


# ✅ CREATE COLLECTION SAFELY
def create_collection():
    try:
        print(f"📦 Ensuring collection exists: {COLLECTION}")

        collections = client.get_collections().collections
        existing = [c.name for c in collections]

        if COLLECTION in existing:
            info = client.get_collection(COLLECTION)
            current_size = info.config.params.vectors.size

            if current_size != VECTOR_SIZE:
                print(f"⚠️ Recreating collection (wrong dim: {current_size})")

                client.recreate_collection(
                    collection_name=COLLECTION,
                    vectors_config=VectorParams(
                        size=VECTOR_SIZE,
                        distance=Distance.COSINE
                    )
                )
            else:
                print(f"✅ Collection '{COLLECTION}' already correct (384 dim)")

        else:
            print(f"🆕 Creating new collection: {COLLECTION}")

            client.create_collection(
                collection_name=COLLECTION,
                vectors_config=VectorParams(
                    size=VECTOR_SIZE,
                    distance=Distance.COSINE
                )
            )

    except Exception as e:
        print(f"❌ Error creating collection: {e}")


# ✅ EMBEDDING FUNCTION
def embed(text: str):
    return model.encode(text, normalize_embeddings=True).tolist()


# ✅ SAVE MEMORY
def save_memory(text: str, user_id: str):
    try:
        print(f"💾 Saving memory → collection: {COLLECTION}")

        create_collection()

        embedding = embed(text)

        client.upsert(
            collection_name=COLLECTION,
            points=[
                {
                    "id": abs(hash(text)),
                    "vector": embedding,
                    "payload": {
                        "text": text,
                        "user_id": user_id
                    }
                }
            ]
        )

    except Exception as e:
        print(f"❌ save_memory error: {e}")


# ✅ SEARCH MEMORY
def search_memory(query: str, user_id: str):
    try:
        print(f"🔍 Searching memory → collection: {COLLECTION}")

        create_collection()

        vector = embed(query)

        results = client.query_points(
            collection_name=COLLECTION,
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

        return [r.payload["text"] for r in results.points]

    except Exception as e:
        print(f"❌ search_memory error: {e}")
        return []


# ✅ RUN ON STARTUP
print("🚀 MEMORY MODULE LOADED")
print(f"🔥 ACTIVE COLLECTION: {COLLECTION}")

create_collection()