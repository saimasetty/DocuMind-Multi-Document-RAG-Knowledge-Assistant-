from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import init_db
from app.api.documents import router as documents_router
from app.api.chat import router as chat_router
from app.api.evaluation import router as evaluation_router

Path("data").mkdir(exist_ok=True)
init_db()

app = FastAPI(title="DocuMind RAG API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5174"
],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(evaluation_router)

@app.get("/health")
def health():
    return {"status": "ok", "service": "DocuMind RAG API"}
