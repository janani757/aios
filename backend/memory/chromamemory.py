import uuid
from pathlib import Path

import chromadb

# Database folder
DB_PATH = Path(__file__).parent / "chroma_db"

client = chromadb.PersistentClient(path=str(DB_PATH))

collection = client.get_or_create_collection(
    name="aios_memory"
)


def save_memory(goal: str, execution: str):

    collection.add(
        ids=[str(uuid.uuid4())],
        documents=[execution],
        metadatas=[
            {
                "goal": goal
            }
        ]
    )


def search_memory(query: str, top_k: int = 3):

    result = collection.query(
        query_texts=[query],
        n_results=top_k
    )

    return result


def get_all_memories():

    return collection.get()


def delete_all_memories():

    all_docs = collection.get()

    ids = all_docs.get("ids", [])

    if ids:

        collection.delete(ids=ids)