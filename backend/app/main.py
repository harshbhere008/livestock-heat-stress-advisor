"""FastAPI application entry point with CORS, rate limiting, and health check."""

from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.api.routes import router as v1_router
from backend.app.core.config import settings
from backend.app.database.db import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("livestock_api")

_RATE_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables on startup."""
    init_db()
    logger.info("Database initialized (%s)", settings.environment)
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.cors_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next) -> Response:
    """Simple per-IP sliding-window rate limiter."""
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    bucket = _RATE_BUCKETS[client_ip]
    while bucket and now - bucket[0] > 60.0:
        bucket.popleft()
    if len(bucket) >= settings.rate_limit_per_min:
        return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded."})
    bucket.append(now)
    return await call_next(request)


@app.get("/health")
def health_check() -> dict[str, str]:
    """Public health check endpoint for Render/Railway/uptime monitors."""
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


app.include_router(v1_router)
