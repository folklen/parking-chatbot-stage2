from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    sqlite_path: str = os.getenv("SQLITE_PATH", "parking.db")
    static_data_path: str = os.getenv("STATIC_DATA_PATH", "data/static/parking_faq.md")
    static_index_path: str = os.getenv("STATIC_INDEX_PATH", "data/faiss_index")
    static_index_name: str = os.getenv("STATIC_INDEX_NAME", "parking-knowledge-base")
    top_k: int = int(os.getenv("TOP_K", "4"))
    pii_placeholder: str = "[REDACTED]"
