# DocuMind — Multi-Document RAG Knowledge Assistant

Portfolio-ready RAG application: upload PDF/TXT/DOCX documents, index them into ChromaDB, retrieve relevant chunks for EVERY question, and generate grounded answers with an LLM. Answers include document/page/source previews.

## Stack
- Frontend: React + Vite
- Backend: Python + FastAPI + Pydantic
- RAG: LangChain text splitter + SentenceTransformers embeddings + ChromaDB
- LLM: OpenAI API OR local Ollama (switch through `.env`)
- App database: SQLite

## Key RAG rule
Recent chat history is only used to understand follow-up questions. It is never the source of facts. Document retrieval runs for every question.

## Setup — Windows PowerShell

### Backend
```powershell
cd server
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and choose ONE LLM:

OpenAI:
```env
LLM_PROVIDER=openai
OPENAI_API_KEY=your_key
OPENAI_MODEL=gpt-4o-mini
```

Ollama:
```env
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2:3b
```

Start:
```powershell
uvicorn app.main:app --reload --port 8000
```
API docs: http://127.0.0.1:8000/docs

### Frontend
Open another terminal:
```powershell
cd client
npm install
npm run dev
```
Open the Vite URL, normally http://localhost:5173

## Demo
Upload the files in `sample_documents/`:
- Leave_Policy.txt
- Travel_Policy.txt
- Employee_Handbook.docx
- Travel_Policy.pdf

Try:
- What is the casual leave entitlement?
- What is the travel reimbursement limit?
- Who approves travel expenses above the standard limit?
- What about casual leave?
- What is the company's office dog policy?

The last question should refuse because the information is absent.

## APIs
- GET /health
- POST /documents/upload
- GET /documents
- DELETE /documents/{document_id}
- POST /chat/sessions
- GET /chat/sessions/{session_id}/messages
- POST /chat
- POST /evaluation/retrieval

## RAG flow
1. Validate file type and size.
2. SHA-256 hash prevents duplicate indexing.
3. Extract text and page metadata.
4. Split into overlapping chunks.
5. Generate local semantic embeddings.
6. Store vectors + metadata in ChromaDB.
7. Embed every user question.
8. Retrieve top-k chunks and filter weak matches.
9. Send retrieved context + last few chat messages to LLM.
10. Return answer + sources.
11. Store chat messages in SQLite.

## Interview explanation
"I built a multi-document RAG knowledge assistant. Users upload PDF, TXT, or DOCX files. The backend validates and hashes files, extracts text with page metadata, splits it into overlapping chunks, creates local embeddings, and stores those vectors in ChromaDB. For every question, it retrieves the most relevant chunks across all uploaded documents and passes those chunks plus a small recent chat history to an LLM. Chat history is only for follow-up understanding; documents remain the source of truth. The UI returns source document, page number, chunk preview, and similarity score. SQLite stores documents and conversations."

## Evaluation
Use `evaluation/questions.json` as a starter set. Add about 20 questions for your final portfolio evaluation:
- answer clearly exists
- answer requires another section
- answer requires multiple documents
- missing answer
- follow-up question
- ambiguous wording

Measure retrieval hit rate and correct refusal rate. Manually label groundedness for the final answer.

## Folder structure
```text
DocuMind-RAG-Final/
  server/
    app/
      api/
      database/
      models/
      services/
      utils/
      main.py
    tests/
    requirements.txt
    .env.example
  client/
    src/
    package.json
    vite.config.js
  evaluation/
  sample_documents/
```
