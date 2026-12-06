import hashlib
from pathlib import Path
from fastapi import HTTPException, UploadFile
from app.config import settings

ALLOWED_EXTENSIONS = {".pdf", ".txt", ".docx"}

async def read_and_validate_upload(file: UploadFile) -> bytes:
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        raise HTTPException(400, "Unsupported file type. Use PDF, TXT, or DOCX.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(413, f"File is too large. Maximum size is {settings.max_file_size_mb} MB.")
    return data

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
