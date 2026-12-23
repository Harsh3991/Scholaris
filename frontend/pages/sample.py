import json
from pathlib import Path

import streamlit as st
from components.source_view import source_view

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "sample_report.json"
sample = json.loads(SAMPLE_PATH.read_text(encoding="utf-8"))

st.header("Sample report")
st.warning(
    "Static portfolio sample, not a live research run. "
    "No web search or Gemini request was made to create this page."
)

st.markdown(sample["report"])

col1, col2 = st.columns(2)
col1.download_button(
    "Download sample Markdown",
    sample["report"],
    file_name="scholaris-sample-report.md",
    mime="text/markdown",
)
col2.download_button(
    "Download sample JSON",
    json.dumps(sample, indent=2),
    file_name="scholaris-sample-report.json",
    mime="application/json",
)

source_view(sample["sources"])
