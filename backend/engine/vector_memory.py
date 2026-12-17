import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

model = SentenceTransformer("all-MiniLM-L6-v2")

dimension = 384
index = faiss.IndexFlatL2(dimension)

memory_store = []

def add_memory(text):
    vec = model.encode([text])[0]
    index.add(np.array([vec]))
    memory_store.append(text)

def search_memory(query, k=3):
    if len(memory_store) == 0:
        return []

    vec = model.encode([query])[0]
    D, I = index.search(np.array([vec]), k)

    return [memory_store[i] for i in I[0] if i < len(memory_store)]