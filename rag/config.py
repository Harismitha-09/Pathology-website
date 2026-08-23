"""
ApexPath Diagnostics - RAG Configuration
Handles environment variables, API endpoints, model selection, and paths.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load .env file if present
load_dotenv(os.path.join(BASE_DIR, '.env'))

class RAGConfig:
    # OpenRouter API Credentials & Settings
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
    OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1").rstrip('/')
    OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini")
    SITE_URL = os.getenv("SITE_URL", "http://127.0.0.1:5000")
    SITE_NAME = os.getenv("SITE_NAME", "ApexPath Pathology AI Assistant")

    # Document & Vector Store Directories
    DOCUMENTS_DIR = os.path.join(BASE_DIR, "documents")
    UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
    CACHE_DIR = os.path.join(BASE_DIR, ".rag_cache")

    # Chunking & Retrieval Parameters
    CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "550"))
    CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "80"))
    TOP_K = int(os.getenv("TOP_K", "3"))
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.15"))

    # Allowed Upload File Extensions
    ALLOWED_EXTENSIONS = {'.txt', '.pdf', '.md', '.csv', '.json'}

    @classmethod
    def ensure_directories(cls):
        """Ensure all required folders exist."""
        for path in [cls.DOCUMENTS_DIR, cls.UPLOADS_DIR, cls.CACHE_DIR]:
            os.makedirs(path, exist_ok=True)

    @classmethod
    def is_api_key_configured(cls) -> bool:
        """Check if a valid OpenRouter API key is present."""
        return bool(cls.OPENROUTER_API_KEY and len(cls.OPENROUTER_API_KEY) > 10)
