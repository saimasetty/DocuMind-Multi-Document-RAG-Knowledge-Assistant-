from io import BytesIO
from pathlib import Path
from pypdf import PdfReader
from docx import Document as DocxDocument
from langchain_text_splitters import RecursiveCharacterTextSplitter
from app.config import settings

def extract_pages(file_name, data):
    suffix = Path(file_name).suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(BytesIO(data))
        pages = []
        for number, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            if text:
                pages.append({"text": text, "page_number": number})
        if not pages:
            raise ValueError("No readable text found. This may be a scanned PDF; OCR is not enabled yet.")
        return pages
    if suffix == ".txt":
        text = data.decode("utf-8", errors="replace").strip()
        if not text:
            raise ValueError("TXT file contains no readable text.")
        return [{"text": text, "page_number": None}]
    if suffix == ".docx":
        doc = DocxDocument(BytesIO(data))
        text = "\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())
        if not text:
            raise ValueError("DOCX file contains no readable text.")
        return [{"text": text, "page_number": None}]
    raise ValueError("Unsupported file type.")

def split_pages(pages):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=lambda x: len(x.split()),
        separators=["\n\n", "\n", ". ", " ", ""]
    )
    chunks = []
    index = 0
    for page in pages:
        for text in splitter.split_text(page["text"]):
            chunks.append({
                "text": text.strip(),
                "page_number": page["page_number"],
                "chunk_index": index
            })
            index += 1
    return chunks
