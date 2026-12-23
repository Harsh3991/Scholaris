import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

APP_NAME = "Scholaris"
APP_ENV = os.getenv("APP_ENV", "development")
ALLOWED_ORIGINS = [
    o.strip()
    for o in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:8501"
    ).split(",")
    if o.strip()
]
MAX_BODY_BYTES = 10_000
RATE_LIMIT_PER_MIN = 10
SESSION_TTL_S = 3600