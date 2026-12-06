from datetime import datetime, timezone
from uuid import uuid4
from fastapi import APIRouter, HTTPException
from app.database.connection import create_session, session_exists, add_message, get_messages
from app.models.schemas import ChatRequest, ChatResponse, SessionOut
from app.services.rag_service import answer_question

router = APIRouter(tags=["Chat"])

@router.post("/chat/sessions", response_model=SessionOut)
def new_session():
    session_id = str(uuid4())
    created = datetime.now(timezone.utc).isoformat()
    create_session(session_id, created)
    return {"session_id": session_id, "created_at": created}

@router.get("/chat/sessions/{session_id}/messages")
def messages(session_id):
    if not session_exists(session_id):
        raise HTTPException(404, "Chat session not found.")
    return [dict(r) for r in get_messages(session_id)]

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if not session_exists(request.session_id):
        raise HTTPException(404, "Chat session not found.")
    now = datetime.now(timezone.utc).isoformat()
    add_message(request.session_id, "user", request.question, now)
    try:
        answer, sources = answer_question(request.session_id, request.question)
    except Exception as exc:
        answer, sources = f"RAG service error: {exc}", []
    add_message(request.session_id, "assistant", answer, datetime.now(timezone.utc).isoformat())
    return {"answer": answer, "sources": sources, "used_retrieval": bool(sources)}
