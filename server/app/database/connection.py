import sqlite3
from pathlib import Path
from app.config import settings

def get_connection():
    db = Path(settings.database_path)
    db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.executescript('''
        CREATE TABLE IF NOT EXISTS documents (
            id TEXT PRIMARY KEY,
            file_name TEXT NOT NULL,
            file_hash TEXT NOT NULL UNIQUE,
            file_type TEXT NOT NULL,
            uploaded_at TEXT NOT NULL,
            total_chunks INTEGER NOT NULL DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS chat_sessions (
            id TEXT PRIMARY KEY,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('user','assistant')),
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS evaluation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            expected_document TEXT,
            retrieved_document TEXT,
            retrieved_in_top_k INTEGER NOT NULL,
            answer_grounded INTEGER,
            notes TEXT,
            created_at TEXT NOT NULL
        );
        ''')

def find_document_by_hash(file_hash):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM documents WHERE file_hash=?", (file_hash,)).fetchone()

def insert_document(doc):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO documents VALUES (?,?,?,?,?,?)",
            (doc["id"], doc["file_name"], doc["file_hash"], doc["file_type"],
             doc["uploaded_at"], doc["total_chunks"])
        )

def list_documents():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM documents ORDER BY uploaded_at DESC").fetchall()

def delete_document(document_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM documents WHERE id=?", (document_id,))

def create_session(session_id, created_at):
    with get_connection() as conn:
        conn.execute("INSERT INTO chat_sessions VALUES (?,?)", (session_id, created_at))

def session_exists(session_id):
    with get_connection() as conn:
        return conn.execute("SELECT 1 FROM chat_sessions WHERE id=?", (session_id,)).fetchone() is not None

def add_message(session_id, role, message, created_at):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO chat_messages(session_id,role,message,created_at) VALUES(?,?,?,?)",
            (session_id, role, message, created_at)
        )

def get_messages(session_id):
    with get_connection() as conn:
        return conn.execute(
            "SELECT role,message,created_at FROM chat_messages WHERE session_id=? ORDER BY id",
            (session_id,)
        ).fetchall()
