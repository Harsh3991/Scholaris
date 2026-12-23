# Scholaris Setup and Demo Guide

Scholaris is a research assistant with a Streamlit frontend, FastAPI backend, local sentence-transformer embeddings, ChromaDB retrieval, and a LangGraph research workflow.

## Requirements

- Python 3.11
- Git Bash on Windows (commands below use Git Bash syntax)
- Internet access to install packages and download the embedding model the first time it is used

## Install

From Git Bash, change to the project root and create the environment:

```bash
cd ~/OneDrive/Desktop/k/Scholaris
py -3.11 --version
py -3.11 -m venv .venv
source .venv/Scripts/activate
python -m pip install --upgrade pip
python -m pip install --index-url https://download.pytorch.org/whl/cpu torch
python -m pip install -r requirements-dev.txt
```

`requirements.txt` contains runtime dependencies. `requirements-dev.txt` installs those dependencies plus pytest, pytest-cov, and Ruff. The first live research run downloads the public `sentence-transformers/all-MiniLM-L6-v2` embedding model; no Hugging Face token is required.

## Configure API keys

Live research needs API keys for both web search and language-model generation:

- `GEMINI_API_KEY`: create a key in [Google AI Studio](https://aistudio.google.com/apikey).
- `TAVILY_API_KEY`: create a key in the [Tavily dashboard](https://app.tavily.com/).

Copy the example file to `.env` and add your keys locally:

```bash
cp .env.example .env
```

Set the key values in `.env` without quotes or extra spaces. **Do not commit or share `.env`, and never paste API keys into chats, screenshots, logs, or issue reports.** If a key is exposed, revoke it and create a replacement.

### Environment variables

| Variable | Required? | Default / purpose |
|---|---|---|
| `GEMINI_API_KEY` | For live research | Google Gemini API credential. |
| `TAVILY_API_KEY` | For live research | Tavily web-search credential. |
| `GEMINI_MODEL` | No | Defaults to `gemini-3.5-flash-lite`; set to another model available to your key that supports `generateContent`. |
| `BACKEND_URL` | No | Frontend backend address; defaults to `http://127.0.0.1:8000`. |
| `ALLOWED_ORIGINS` | No | Backend CORS allowlist; defaults to `http://localhost:8501`. For multiple origins, use comma-separated URLs. |
| `APP_ENV` | No | Backend environment label; defaults to `development`. |
| `CHROMA_PERSIST_DIR` | No | ChromaDB persistence folder; defaults to `chroma_db` in the project root. |
| `PORT` | Docker only | Backend container port; defaults to `8000`. |

To see which text-generation models your key can list, with `.env` configured and the virtual environment active:

```bash
python -c "from ai_engine import config; from google import genai; c=genai.Client(api_key=config.GEMINI_API_KEY); [print(m.name.removeprefix('models/')) for m in c.models.list() if 'generateContent' in (m.supported_actions or [])]"
```

The list indicates models exposed to the key; it does not guarantee current capacity or free-tier quota for every model.

## Run the offline sample

The **Sample report** page is a static, clearly labeled example with citations to public sources. It demonstrates the report layout, source list, and Markdown/JSON downloads; it is not generated live and makes no Gemini or Tavily calls.

You can run just the frontend to view it; API keys and a running backend are not needed:

```bash
python -m streamlit run frontend/app.py
```

Open [http://localhost:8501](http://localhost:8501) and choose **Sample report** in the sidebar. The sidebar may show **Backend unavailable** in this mode; that does not prevent viewing the sample.

## Run live research

Open two Git Bash terminals in the project root and activate `.venv` in each.

Terminal 1 - backend:

```bash
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
```

Terminal 2 - frontend:

```bash
python -m streamlit run frontend/app.py
```

Open [http://localhost:8501](http://localhost:8501), choose **Research**, and submit a topic. The backend API documentation is available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

## Free-tier and availability notes

Free API access does not mean unlimited or always-available access. Gemini limits vary by model and Google AI Studio project, and availability can change. A model appearing in the model list does not guarantee capacity at request time. A `503 UNAVAILABLE` response indicates temporary provider capacity/availability trouble; a `429` response indicates a rate/quota limit. Check your [active Gemini API rate limits](https://aistudio.google.com/rate-limit?timeRange=last-28-days) and the Tavily dashboard for account-specific limits.

For a portfolio link, keep the sample report available and identify it honestly as static. Do not describe sample content as the result of a live research run. Live research requires working Gemini and Tavily credentials and is subject to their service availability.

If live research fails, inspect the backend terminal for the diagnostic message. Never share credentials when asking for help.

## Tests and retrieval evaluation

The test suite mocks Gemini and Tavily calls, so it can run without API keys or API charges:

```bash
python -m pytest -q
```

Run the local retrieval benchmark with:

```bash
python -m ai_engine.evaluation.run_retrieval_benchmark
```

The benchmark uses six labeled questions and nine curated summaries of public sources, with the local sentence-transformer model and ChromaDB. It makes no Gemini or Tavily calls. Its checked-in results are in `evaluation/results/retrieval_benchmark.json`; because the corpus is small and uses curated summaries rather than full articles or live search results, treat the metrics as an initial baseline, not a general retrieval-quality claim.

## Optional: Docker backend

The Dockerfile builds and runs the backend only; it does not include the Streamlit frontend. From the project root:

```bash
docker build -t scholaris .
docker run --rm --env-file .env -e CHROMA_PERSIST_DIR=/tmp/chroma_db -p 8000:8000 scholaris
```

Run the Streamlit frontend locally in a separate terminal and leave `BACKEND_URL=http://127.0.0.1:8000` in `.env`.
