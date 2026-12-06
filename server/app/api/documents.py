from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.database.connection import find_document_by_hash, insert_document, list_documents, delete_document as db_delete
from app.models.schemas import DocumentOut
from app.services.document_service import extract_pages, split_pages
from app.services.embedding_service import embedding_service
from app.services.vector_store_service import add_chunks, delete_document as vector_delete
from app.utils.file_validation import read_and_validate_upload, sha256_bytes

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", response_model=DocumentOut)
async def upload_document(file: UploadFile = File(...)):
    data = await read_and_validate_upload(file)
    file_name = file.filename or "unnamed"
    file_hash = sha256_bytes(data)
    duplicate = find_document_by_hash(file_hash)
    if duplicate:
        raise HTTPException(409, f"This document is already indexed as '{duplicate['file_name']}'.")

    try:
        pages = extract_pages(file_name, data)
        chunks = split_pages(pages)
        if not chunks:
            raise ValueError("No text chunks were produced.")
        embeddings = embedding_service.embed_documents([c["text"] for c in chunks])
    except Exception as exc:
        raise HTTPException(400, str(exc)) from exc

    document_id = str(uuid4())
    timestamp = datetime.now(timezone.utc).isoformat()
    suffix = Path(file_name).suffix.lower()
    upload_dir = Path("data/uploads")
    upload_dir.mkdir(parents=True, exist_ok=True)
    (upload_dir / f"{document_id}{suffix}").write_bytes(data)

    try:
        add_chunks(document_id, file_name, chunks, embeddings)
        insert_document({
            "id": document_id, "file_name": file_name, "file_hash": file_hash,
            "file_type": suffix.lstrip("."), "uploaded_at": timestamp,
            "total_chunks": len(chunks)
        })
    except Exception:
        vector_delete(document_id)
        raise

    return {
        "id": document_id, "file_name": file_name, "file_hash": file_hash,
        "file_type": suffix.lstrip("."), "uploaded_at": timestamp,
        "total_chunks": len(chunks)
    }

@router.get("", response_model=list[DocumentOut])
def get_documents():
    return [dict(row) for row in list_documents()]

@router.delete("/{document_id}")
def remove_document(document_id):
    vector_delete(document_id)
    db_delete(document_id)
    return {"message": "Document metadata and vector chunks deleted."}
