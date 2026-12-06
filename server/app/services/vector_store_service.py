from pathlib import Path
import chromadb
from app.config import settings

Path(settings.chroma_path).mkdir(parents=True, exist_ok=True)
client = chromadb.PersistentClient(path=settings.chroma_path)
collection = client.get_or_create_collection(
    name="documind_chunks",
    metadata={"hnsw:space": "cosine"}
)

def add_chunks(document_id, document_name, chunks, embeddings):
    ids = [f"{document_id}_{c['chunk_index']}" for c in chunks]
    collection.add(
        ids=ids,
        documents=[c["text"] for c in chunks],
        embeddings=embeddings,
        metadatas=[{
            "document_id": document_id,
            "document_name": document_name,
            "page_number": c["page_number"] if c["page_number"] is not None else -1,
            "chunk_index": c["chunk_index"]
        } for c in chunks]
    )
    return ids

def search(query_embedding, top_k, threshold):
    if collection.count() == 0:
        return []
    result = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )
    hits = []
    for text, meta, distance in zip(result["documents"][0], result["metadatas"][0], result["distances"][0]):
        similarity = max(0.0, min(1.0, 1.0 - float(distance)))
        if similarity >= threshold:
            hits.append({"text": text, "metadata": meta, "similarity": similarity})
    return hits

def delete_document(document_id):
    collection.delete(where={"document_id": document_id})
