from pydantic import BaseModel, Field
from typing import Optional

class DocumentOut(BaseModel):
    id: str
    file_name: str
    file_hash: str
    file_type: str
    uploaded_at: str
    total_chunks: int

class Source(BaseModel):
    document_id: str
    document_name: str
    page_number: Optional[int] = None
    chunk_id: str
    chunk_text: str
    similarity: float

class ChatRequest(BaseModel):
    session_id: str
    question: str = Field(min_length=1, max_length=4000)

class ChatResponse(BaseModel):
    answer: str
    sources: list[Source]
    used_retrieval: bool

class SessionOut(BaseModel):
    session_id: str
    created_at: str
