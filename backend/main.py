import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from ai_engine.services.llm_service import LLMError
from backend import config
from backend.api import chat_routes, health_routes, research_routes
from backend.services import session_service


_hits: dict[str, deque] = defaultdict(deque)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    session_service.clear_all()


app = FastAPI(
    title=f"{config.APP_NAME} API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.ALLOWED_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def limit_requests(request: Request, call_next):
    if request.method == "POST":
        if int(request.headers.get("content-length", 0)) > config.MAX_BODY_BYTES:
            return JSONResponse(
                {"detail": "Request body too large"},
                status_code=413,
            )

        q, now = _hits[request.client.host], time.time()

        while q and now - q[0] > 60:
            q.popleft()

        if len(q) >= config.RATE_LIMIT_PER_MIN:
            return JSONResponse(
                {"detail": "Too many requests. Please wait a minute."},
                status_code=429,
            )

        q.append(now)

    return await call_next(request)


@app.exception_handler(LLMError)
async def llm_error_handler(request: Request, exc: LLMError):
    return JSONResponse(
        {"detail": str(exc)},
        status_code=502,
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(request: Request, exc: Exception):
    return JSONResponse(
        {"detail": "Internal server error"},
        status_code=500,
    )


app.include_router(health_routes.router)
app.include_router(research_routes.router)
app.include_router(chat_routes.router)