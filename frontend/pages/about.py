import streamlit as st


st.header("About Scholaris")

st.markdown(
    """
    Scholaris is an AI research assistant. Enter a topic and it searches the web,
    processes the sources, retrieves the most relevant passages with semantic search,
    analyses and verifies the findings with multiple AI agents, and produces a
    structured report with citations.

    *Features*
    - Autonomous web research with a follow-up search when evidence is weak
    - Retrieval-Augmented Generation with Sentence Transformers and ChromaDB
    - Multi-agent analysis, verification and report generation orchestrated with LangGraph
    - Cited follow-up questions grounded in each research session
    - Markdown and JSON export

    *Technology stack*
    Python, Google Gemini, Tavily, Sentence Transformers (all-MiniLM-L6-v2),
    ChromaDB, LangGraph, FastAPI, Uvicorn, Pydantic, HTTPX, Streamlit,
    Requests, Plotly, Pandas

    *Architecture*
    Streamlit frontend -> FastAPI backend -> AI engine
    (agents, RAG, LangGraph workflow) -> Tavily and Gemini APIs

    *Repository:* [GitHub](https://github.com/YOUR_USERNAME/ai-research-assistant)

    *Developer:* YOUR_NAME
    """
)