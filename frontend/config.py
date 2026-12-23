import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


def _setting(name: str, default: str) -> str:
    try:
        return st.secrets[name]
    except Exception:
        return os.getenv(name, default)


APP_NAME = "Scholaris"

BACKEND_URL = _setting(
    "BACKEND_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

REQUEST_TIMEOUT_S = 60
POLL_INTERVAL_S = 3