# Scholaris

AI-powered autonomous research assistant using RAG, LLMs and multi-agent workflows.

Enter a research topic and Scholaris searches the web, processes the sources, retrieves the most relevant passages with semantic search, analyses and verifies the findings with multiple AI agents, and produces a structured, cited report. Follow-up questions are answered from the same research session.

## Getting Started

See [README_SETUP.md](README_SETUP.md) for installation, environment variables, API/free-tier limitations, the offline sample report, and test/evaluation commands.

## Features

- Web research via Tavily with a limited follow-up search when evidence is weak.
- Chunking and local embeddings (sentence-transformers/all-MiniLM-L6-v2) stored in ChromaDB
- Multi-agent analysis, verification and report generation orchestrated with LangGraph
- Structured report with executive summary, findings, benefits, challenges, outlook and references
- Grounded follow-up Q&A with validated citations
- Markdown and JSON export

## Architecture

```text
Streamlit frontend -> FastAPI backend -> AI engine (LangGraph)
 research -> process -> embed -> retrieve
 -> analyze -> verify -> (research again | report)
External APIs: Tavily (search), Google Gemini (LLM)
```

## Project Structure

- `ai_engine/` - agents, RAG pipeline, services, LangGraph workflow, evaluation
- `backend/` - FastAPI application, routes, schemas, session management
- `frontend/` - Streamlit application and components
- `tests/` - pytest suite (external APIs are mocked)
- `evaluation/` - retrieval evaluation dataset and results

## Technology Stack

Python, Google Gemini, Tavily, Sentence Transformers, ChromaDB, LangGraph, FastAPI, Uvicorn, Pydantic, HTTPX, Streamlit, Requests, Plotly, Pandas, Pytest, Ruff, Docker

## License

MIT
