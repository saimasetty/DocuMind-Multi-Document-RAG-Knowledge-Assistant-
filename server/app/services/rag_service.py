from app.config import settings
from app.database.connection import get_messages
from app.services.embedding_service import embedding_service
from app.services.vector_store_service import search
from app.services.llm_service import generate_answer

def retrieve(question):
    return search(
        embedding_service.embed_query(question),
        settings.top_k,
        settings.similarity_threshold
    )

def history_text(session_id):
    rows = get_messages(session_id)[-settings.recent_messages:]
    return "\n".join(f"{r['role'].upper()}: {r['message']}" for r in rows)

def answer_question(session_id, question):
    hits = retrieve(question)
    if not hits:
        return "I could not find this information in the uploaded documents.", []

    context = []
    sources = []
    for i, hit in enumerate(hits, 1):
        meta = hit["metadata"]
        page = meta.get("page_number", -1)
        page_label = "N/A" if page == -1 else str(page)
        context.append(
            f"[Source {i}]\nDocument: {meta['document_name']}\n"
            f"Page: {page_label}\nContent: {hit['text']}"
        )
        sources.append({
            "document_id": meta["document_id"],
            "document_name": meta["document_name"],
            "page_number": None if page == -1 else int(page),
            "chunk_id": f"{meta['document_id']}_{meta['chunk_index']}",
            "chunk_text": hit["text"],
            "similarity": round(hit["similarity"], 4)
        })

    answer = generate_answer(question, "\n\n".join(context), history_text(session_id))
    return answer, sources
