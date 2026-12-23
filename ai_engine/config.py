import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

def is_set(value: str) -> bool:
 return bool(value) and not value.startswith("your_")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHROMA_PERSIST_DIR = os.getenv("CHROMA_PERSIST_DIR") or str(ROOT / "chroma_db")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150
RETRIEVAL_TOP_K = 5
MAX_SOURCES = 8
SEARCH_RESULTS_PER_QUERY = 5
MAX_CONTENT_CHARS = 6000
MAX_RESEARCH_ITERATIONS = 2
RESEARCH_TIMEOUT_S = 300
LLM_TIMEOUT_S = 60