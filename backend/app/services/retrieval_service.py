import faiss
import numpy as np

from app.services.embedding_service import get_embedding

vector_index = None
metadata_store = []


def build_index(chunks: list[dict]):
    global vector_index, metadata_store

    if not chunks:
        vector_index = None
        metadata_store = []
        return

    texts = [chunk["text"] for chunk in chunks]
    embeddings = [get_embedding(text) for text in texts]
    embeddings = np.array(embeddings).astype("float32")

    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    vector_index = index
    metadata_store = chunks


def search(query: str, top_k=5):
    if vector_index is None or not metadata_store:
        return []

    effective_k = min(top_k, len(metadata_store))
    query_embedding = np.array([get_embedding(query)]).astype("float32")
    distances, indices = vector_index.search(query_embedding, effective_k)

    seen = set()
    results = []

    for idx in indices[0]:
        if 0 <= idx < len(metadata_store):
            chunk = metadata_store[idx]
            chunk_key = (chunk.get("file_path", ""), chunk.get("name", ""), chunk.get("type", ""))

            if chunk_key not in seen:
                seen.add(chunk_key)
                results.append(chunk)

    return results