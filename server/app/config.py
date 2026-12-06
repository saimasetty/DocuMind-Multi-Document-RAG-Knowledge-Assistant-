from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    llm_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2:3b"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    max_file_size_mb: int = 20
    top_k: int = 5
    similarity_threshold: float = 0.35
    chunk_size: int = 600
    chunk_overlap: int = 100
    recent_messages: int = 6
    database_path: str = "data/documind.db"
    chroma_path: str = "data/chroma"
    upload_path: str = "data/uploads"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
