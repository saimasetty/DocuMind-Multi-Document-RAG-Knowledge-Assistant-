from fastapi import APIRouter
from pydantic import BaseModel
from app.config import settings
from app.services.rag_service import retrieve

router = APIRouter(prefix="/evaluation", tags=["Evaluation"])

class RetrievalRequest(BaseModel):
    question: str
    expected_document: str

@router.post("/retrieval")
def retrieval(request: RetrievalRequest):
    hits = retrieve(request.question)
    names = [h["metadata"]["document_name"] for h in hits]
    expected = request.expected_document.lower()
    return {
        "question": request.question,
        "expected_document": request.expected_document,
        "top_k": settings.top_k,
        "retrieved_documents": names,
        "retrieved_in_top_k": bool(expected) and any(expected in n.lower() for n in names)
    }
